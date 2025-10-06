from django.core.management.base import BaseCommand
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from news.models import Subscription, Post, Category
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Отправляет еженедельную рассылку новых статей подписчикам'

    def add_arguments(self, parser):
        parser.add_argument(
            '--test',
            action='store_true',
            help='Тестовый режим - отправляет только одному пользователю',
        )

    def handle(self, *args, **options):
        test_mode = options['test']

        # Дата неделю назад
        week_ago = timezone.now() - timedelta(days=7)

        # Собираем статистику
        emails_sent = 0
        categories_processed = set()

        if test_mode:
            # В тестовом режиме отправляем только одному пользователю
            test_user = User.objects.filter(email__isnull=False).first()
            if test_user:
                self.send_weekly_digest_to_user(test_user, week_ago)
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Тестовое письмо отправлено пользователю {test_user.email}')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('❌ Нет пользователей с email для тестирования')
                )
            return

        # Получаем все категории с подписчиками
        categories_with_subscribers = Category.objects.filter(
            subscribers__isnull=False
        ).distinct()

        for category in categories_with_subscribers:
            categories_processed.add(category.name)

            # Получаем подписчиков категории
            subscriptions = Subscription.objects.filter(category=category)

            for subscription in subscriptions:
                user = subscription.user
                if user.email:  # Только пользователи с email
                    self.send_weekly_digest_to_user(user, week_ago)
                    emails_sent += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Еженедельная рассылка отправлена! '
                f'Писем: {emails_sent}, Категорий: {len(categories_processed)}'
            )
        )

    def send_weekly_digest_to_user(self, user, week_ago):
        """Отправляет еженедельную подборку статей пользователю"""
        # Статьи за последнюю неделю в категориях, на которые подписан пользователь
        user_subscriptions = Subscription.objects.filter(user=user)
        subscribed_categories = [sub.category for sub in user_subscriptions]

        recent_articles = Post.objects.filter(
            post_type='AR',
            categories__in=subscribed_categories,
            created_at__gte=week_ago
        ).distinct().order_by('-created_at')

        if not recent_articles:
            return  # Нет новых статей

        subject = f'📰 Еженедельная подборка статей от News Portal'

        # Создаем HTML версию письма
        html_content = render_to_string('emails/weekly_digest.html', {
            'user': user,
            'articles': recent_articles,
            'week_ago': week_ago,
            'site_url': 'http://127.0.0.1:8000'
        })

        # Создаем текстовую версию
        text_content = self.create_text_digest(user, recent_articles, week_ago)

        try:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email]
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()
        except Exception as e:
            print(f"❌ Ошибка отправки weekly digest для {user.email}: {e}")

    def create_text_digest(self, user, articles, week_ago):
        """Создает текстовую версию еженедельной подборки"""
        text = f"""Еженедельная подборка статей

Здравствуйте, {user.username}!

За последнюю неделю в категориях, на которые вы подписаны, появились новые статьи:

"""
        for article in articles:
            article_url = f"http://127.0.0.1:8000/news/articles/{article.pk}/"
            categories = ", ".join([cat.name for cat in article.categories.all()])

            text += f"""
📖 {article.title}
   Автор: {article.author.user.username}
   Категории: {categories}
   Дата: {article.created_at.strftime('%d.%m.%Y')}
   Ссылка: {article_url}
   {article.preview()}

"""

        text += """
С уважением,
Команда News Portal

Если вы хотите изменить настройки подписок, посетите ваш личный кабинет.
"""
        return text
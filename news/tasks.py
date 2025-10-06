from celery import shared_task
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from .models import Post, Category, Subscription
from datetime import datetime, timedelta


@shared_task
def send_notifications(preview, pk, title, subscribers_emails):
    """Асинхронная отправка уведомлений о новой статье"""
    try:
        html_content = render_to_string(
            'news/post_created_email.html',
            {
                'preview': preview,
                'link': f'{settings.SITE_URL}/news/{pk}',
                'title': title
            }
        )

        msg = EmailMultiAlternatives(
            subject=f'Новая публикация: {title}',
            body=preview,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=subscribers_emails,
        )

        msg.attach_alternative(html_content, "text/html")
        msg.send()

        print(f"✅ Уведомления отправлены для статьи '{title}'")
        return f"Уведомления отправлены для: {title}"

    except Exception as e:
        print(f"❌ Ошибка отправки уведомлений: {e}")
        return f"Ошибка: {e}"


@shared_task
def weekly_newsletter():
    """Еженедельная рассылка новых статей"""
    try:
        today = datetime.now()
        last_week = today - timedelta(days=7)

        # Получаем посты за последнюю неделю
        posts = Post.objects.filter(created_at__gte=last_week, post_type='NW')

        if not posts.exists():
            print("ℹ️ За последнюю неделю нет новых статей для рассылки")
            return "Нет новых статей"

        # Получаем всех подписчиков
        subscribers_emails = set()
        subscriptions = Subscription.objects.select_related('user', 'category')

        for subscription in subscriptions:
            if subscription.user.email:
                subscribers_emails.add(subscription.user.email)

        if not subscribers_emails:
            print("ℹ️ Нет подписчиков для еженедельной рассылки")
            return "Нет подписчиков"

        html_content = render_to_string(
            'news/weekly_newsletter.html',
            {
                'link': settings.SITE_URL,
                'posts': posts,
                'week_start': last_week.strftime("%d.%m.%Y"),
                'week_end': today.strftime("%d.%m.%Y")
            }
        )

        msg = EmailMultiAlternatives(
            subject=f'Новые статьи за неделю ({last_week.strftime("%d.%m")} - {today.strftime("%d.%m.%Y")})',
            body='В приложении News Portal появились новые статьи за неделю.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=list(subscribers_emails),
        )

        msg.attach_alternative(html_content, "text/html")
        msg.send()

        print(f"✅ Еженедельная рассылка отправлена")
        print(f"   Статей: {posts.count()}")
        print(f"   Подписчиков: {len(subscribers_emails)}")
        return f"Рассылка отправлена {len(subscribers_emails)} подписчикам"

    except Exception as e:
        print(f"❌ Ошибка отправки еженедельной рассылки: {e}")
        return f"Ошибка: {e}"


@shared_task
def send_welcome_email(user_email, username):
    """Приветственное письмо при регистрации"""
    try:
        html_content = render_to_string(
            'news/welcome_email.html',
            {
                'username': username,
                'link': settings.SITE_URL
            }
        )

        msg = EmailMultiAlternatives(
            subject='Добро пожаловать в News Portal!',
            body=f'Приветствуем, {username}! Добро пожаловать в News Portal.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user_email],
        )

        msg.attach_alternative(html_content, "text/html")
        msg.send()

        print(f"✅ Приветственное письмо отправлено для {username}")
        return f"Приветственное письмо отправлено"

    except Exception as e:
        print(f"❌ Ошибка отправки приветственного письма: {e}")
        return f"Ошибка: {e}"
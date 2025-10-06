from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from django.contrib.auth.models import User, Group
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.conf import settings
from .models import Post, Subscription, Category
from datetime import datetime, timedelta


@receiver(post_save, sender=User)
def add_user_to_common_group(sender, instance, created, **kwargs):
    """Автоматически добавляет нового пользователя в группу common"""
    if created:
        common_group, created = Group.objects.get_or_create(name='common')
        instance.groups.add(common_group)
        print(f"✅ Пользователь {instance.username} добавлен в группу common")

        # Отправляем приветственное письмо
        send_welcome_email(instance)


@receiver(m2m_changed, sender=Post.categories.through)
def notify_subscribers(sender, instance, action, **kwargs):
    """Уведомление подписчиков о новой статье в категории"""
    if action == "post_add" and instance.post_type == 'AR':  # Только для статей
        # Получаем категории статьи
        categories = instance.categories.all()

        for category in categories:
            # Получаем всех подписчиков категории
            subscriptions = Subscription.objects.filter(category=category)

            for subscription in subscriptions:
                send_new_article_email(subscription.user, instance, category)


def send_welcome_email(user):
    """Отправка приветственного письма при регистрации"""
    if not user.email:
        return

    subject = 'Добро пожаловать в News Portal!'

    # Создаем HTML версию письма
    html_content = render_to_string('emails/welcome_email.html', {
        'user': user,
        'site_url': 'http://127.0.0.1:8000'
    })

    # Создаем текстовую версию письма
    text_content = f"""
    Добро пожаловать в News Portal, {user.username}!

    Теперь вы можете:
    - Читать новости и статьи
    - Подписываться на интересные категории
    - Получать уведомления о новых статьях
    - Стать автором и публиковать свой контент

    Перейдите на сайт: http://127.0.0.1:8000

    С уважением,
    Команда News Portal
    """

    try:
        # Отправляем письмо
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        print(f"✅ Приветственное письмо отправлено пользователю {user.username}")
    except Exception as e:
        print(f"❌ Ошибка отправки приветственного письма: {e}")


def send_new_article_email(user, article, category):
    """Отправка уведомления о новой статье подписчику"""
    if not user.email:
        return

    subject = f'Новая статья в категории "{category.name}"'
    article_url = f"http://127.0.0.1:8000{reverse('article_detail', args=[article.pk])}"

    # Создаем HTML версию письма
    html_content = render_to_string('emails/new_article_notification.html', {
        'user': user,
        'article': article,
        'category': category,
        'article_url': article_url,
    })

    # Создаем текстовую версию письма
    text_content = f"""
    Здравствуйте, {user.username}!

    В категории "{category.name}" опубликована новая статья:

    "{article.title}"

    {article.preview()}

    Читать полную статью: {article_url}

    С уважением,
    News Portal
    """

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        print(f"✅ Уведомление о новой статье отправлено {user.username}")
    except Exception as e:
        print(f"❌ Ошибка отправки уведомления: {e}")
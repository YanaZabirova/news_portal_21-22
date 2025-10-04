from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from news.models import Post

class Command(BaseCommand):
    help = 'Создает группы common и authors с соответствующими правами'

    def handle(self, *args, **options):
        # Создаем группы
        common_group, created = Group.objects.get_or_create(name='common')
        authors_group, created = Group.objects.get_or_create(name='authors')
        
        # Получаем права для модели Post
        content_type = ContentType.objects.get_for_model(Post)
        post_permissions = Permission.objects.filter(content_type=content_type)
        
        # Добавляем права authors на создание и редактирование постов
        add_permission = Permission.objects.get(codename='add_post')
        change_permission = Permission.objects.get(codename='change_post')
        delete_permission = Permission.objects.get(codename='delete_post')
        
        authors_group.permissions.add(add_permission, change_permission, delete_permission)
        
        # Все новые пользователи автоматически добавляются в common
        # (это делается через сигнал, который мы создадим ниже)
        
        self.stdout.write(
            self.style.SUCCESS('✅ Группы common и authors успешно созданы!')
        )
        self.stdout.write(
            self.style.SUCCESS('✅ Группе authors добавлены права на создание и редактирование постов')
        )
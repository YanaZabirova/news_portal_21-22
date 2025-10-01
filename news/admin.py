from django.contrib import admin
from .models import Author, Category, Post, Comment

# Регистрируем модели для админки
admin.site.register(Author)
admin.site.register(Category)
admin.site.register(Post)
admin.site.register(Comment)
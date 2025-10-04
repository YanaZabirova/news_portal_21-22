from django.urls import path
from . import views
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib import messages


urlpatterns = [
    # Новости
    path('', views.NewsList.as_view(), name='news_list'),
    path('<int:pk>/', views.NewsDetail.as_view(), name='news_detail'),
    path('create/', views.NewsCreate.as_view(), name='news_create'),
    path('<int:pk>/edit/', views.NewsUpdate.as_view(), name='news_edit'),
    path('<int:pk>/delete/', views.NewsDelete.as_view(), name='news_delete'),

    # Статьи
    path('articles/', views.ArticleList.as_view(), name='article_list'),
    path('articles/<int:pk>/', views.ArticleDetail.as_view(), name='article_detail'),
    path('articles/create/', views.ArticleCreate.as_view(), name='article_create'),
    path('articles/<int:pk>/edit/', views.ArticleUpdate.as_view(), name='article_edit'),
    path('articles/<int:pk>/delete/', views.ArticleDelete.as_view(), name='article_delete'),

    # Профиль и авторы
    path('become-author/', views.become_author, name='become_author'),
    path('profile/', views.profile, name='profile'),
]


def yandex_auth_demo(request):
    """Демо-страница для Yandex OAuth"""
    messages.info(request, '🔧 Yandex OAuth находится в настройке. Используйте обычную регистрацию.')
    return redirect('account_signup')


def yandex_auth_callback(request):
    """Демо-колбэк для Yandex OAuth"""
    messages.success(request, '🎉 Yandex OAuth успешно подключен! (демо-режим)')
    return redirect('news_list')


urlpatterns = [
    # Новости
    path('', views.NewsList.as_view(), name='news_list'),
    path('<int:pk>/', views.NewsDetail.as_view(), name='news_detail'),

    # Статьи
    path('articles/', views.ArticleList.as_view(), name='article_list'),
    path('articles/<int:pk>/', views.ArticleDetail.as_view(), name='article_detail'),

    # Yandex OAuth демо
    path('yandex-auth/', yandex_auth_demo, name='yandex_auth'),
    path('yandex-callback/', yandex_auth_callback, name='yandex_callback'),

    # Профиль и авторы
    path('become-author/', views.become_author, name='become_author'),
    path('profile/', views.profile, name='profile'),
]
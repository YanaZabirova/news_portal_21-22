from django.urls import path
from . import views
from django.shortcuts import redirect
from django.contrib import messages

def yandex_auth_demo(request):
    """Демо-страница для Yandex OAuth"""
    messages.info(request, '✅ Yandex OAuth настроен в демо-режиме. Для реальной настройки требуется создание OAuth-приложения в Яндекс.OAuth.')
    return redirect('account_login')

urlpatterns = [
    # Главная страница - список новостей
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

    # Поиск
    path('search/', views.NewsSearch.as_view(), name='news_search'),

    # Yandex OAuth демо
    path('yandex-auth/', yandex_auth_demo, name='yandex_auth'),

    # Профиль и авторы
    path('become-author/', views.become_author, name='become_author'),
    path('profile/', views.profile, name='profile'),

    # Подписки на категории
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:category_id>/subscribe/', views.subscribe_category, name='subscribe_category'),
    path('categories/<int:category_id>/unsubscribe/', views.unsubscribe_category, name='unsubscribe_category'),
    path('my-subscriptions/', views.my_subscriptions, name='my_subscriptions'),
]
from django.urls import path
from .views import (
    NewsList, NewsDetail, NewsSearch,
    # NewsCreate, NewsUpdate, NewsDelete,  # временно закомментируйте
    # ArticleCreate, ArticleUpdate, ArticleDelete  # временно закомментируйте
)

urlpatterns = [
    # Новости
    path('', NewsList.as_view(), name='news_list'),
    path('<int:pk>/', NewsDetail.as_view(), name='news_detail'),
    path('search/', NewsSearch.as_view(), name='news_search'),
    # path('create/', NewsCreate.as_view(), name='news_create'),  # временно закомментируйте
    # path('<int:pk>/edit/', NewsUpdate.as_view(), name='news_edit'),
    # path('<int:pk>/delete/', NewsDelete.as_view(), name='news_delete'),

    # Статьи
    # path('articles/create/', ArticleCreate.as_view(), name='article_create'),  # временно закомментируйте
    # path('articles/<int:pk>/edit/', ArticleUpdate.as_view(), name='article_edit'),
    # path('articles/<int:pk>/delete/', ArticleDelete.as_view(), name='article_delete'),
]  #
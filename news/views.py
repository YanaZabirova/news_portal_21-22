from django.shortcuts import render, get_object_or_404
from .models import Post

def news_list(request):
    """Список всех новостей"""
    # Получаем только новости (не статьи) и сортируем по дате (новые сначала)
    news = Post.objects.filter(post_type=Post.NEWS).order_by('-created_at')
    return render(request, 'news/news_list.html', {'news': news})

def news_detail(request, pk):
    """Детальная страница новости"""
    # Находим новость по ID или показываем ошибку 404
    news = get_object_or_404(Post, pk=pk, post_type=Post.NEWS)
    return render(request, 'news/news_detail.html', {'news': news})

from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.core.paginator import Paginator
from .models import Post, Category
# from .filters import PostFilter
# from .forms import PostForm


# Список новостей с пагинацией
class NewsList(ListView):
    model = Post
    template_name = 'news/news_list.html'
    context_object_name = 'news'
    paginate_by = 10
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = Post.objects.filter(post_type=Post.NEWS).order_by('-created_at')
        return queryset


# Детальная страница новости
class NewsDetail(DetailView):
    model = Post
    template_name = 'news/news_detail.html'
    context_object_name = 'news'

    def get_queryset(self):
        return Post.objects.filter(post_type=Post.NEWS)


# Поиск новостей
class NewsSearch(ListView):
    model = Post
    template_name = 'news/news_search.html'
    context_object_name = 'news'
    paginate_by = 10

    def get_queryset(self):
        queryset = Post.objects.filter(post_type=Post.NEWS).order_by('-created_at')
        self.filterset = PostFilter(self.request.GET, queryset=queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filterset
        return context


# # Создание новости
# class NewsCreate(CreateView):
#     form_class = PostForm
#     model = Post
#     template_name = 'news/news_edit.html'
#     success_url = reverse_lazy('news_list')
#
#     def form_valid(self, form):
#         post = form.save(commit=False)
#         post.post_type = 'NW'
#         return super().form_valid(form)
#
#
# # Редактирование новости
# class NewsUpdate(UpdateView):
#     form_class = PostForm
#     model = Post
#     template_name = 'news/news_edit.html'
#     success_url = reverse_lazy('news_list')
#
#     def get_queryset(self):
#         return Post.objects.filter(post_type=Post.NEWS)
#
#
# # Удаление новости
# class NewsDelete(DeleteView):
#     model = Post
#     template_name = 'news/news_delete.html'
#     success_url = reverse_lazy('news_list')
#
#     def get_queryset(self):
#         return Post.objects.filter(post_type=Post.NEWS)
#
#
# # Создание статьи
# class ArticleCreate(CreateView):
#     form_class = PostForm
#     model = Post
#     template_name = 'news/article_edit.html'
#     success_url = reverse_lazy('news_list')
#
#     def form_valid(self, form):
#         post = form.save(commit=False)
#         post.post_type = 'AR'
#         return super().form_valid(form)
#
#
# # Редактирование статьи
# class ArticleUpdate(UpdateView):
#     form_class = PostForm
#     model = Post
#     template_name = 'news/article_edit.html'
#     success_url = reverse_lazy('news_list')
#
#     def get_queryset(self):
#         return Post.objects.filter(post_type=Post.ARTICLE)
#
#
# # Удаление статьи
# class ArticleDelete(DeleteView):
#     model = Post
#     template_name = 'news/article_delete.html'
#     success_url = reverse_lazy('news_list')
#
#     def get_queryset(self):
#         return Post.objects.filter(post_type=Post.ARTICLE)
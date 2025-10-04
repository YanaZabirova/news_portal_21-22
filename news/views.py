from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .models import Post, Author


class NewsList(ListView):
    model = Post
    template_name = 'news/news_list.html'
    context_object_name = 'news'
    paginate_by = 10
    ordering = ['-created_at']

    def get_queryset(self):
        return Post.objects.filter(post_type='NW').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Добавляем все новости для подсчета длины
        context['news'] = Post.objects.filter(post_type='NW').order_by('-created_at')
        return context


class NewsDetail(DetailView):
    model = Post
    template_name = 'news/news_detail.html'
    context_object_name = 'news_item'

    def get_queryset(self):
        return Post.objects.filter(post_type='NW')


class ArticleList(ListView):
    model = Post
    template_name = 'news/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10
    ordering = ['-created_at']

    def get_queryset(self):
        return Post.objects.filter(post_type='AR').order_by('-created_at')


class ArticleDetail(DetailView):
    model = Post
    template_name = 'news/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        return Post.objects.filter(post_type='AR')


class AuthorRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if not obj.is_author(request.user):
            raise PermissionDenied("Вы можете редактировать только свои записи")
        return super().dispatch(request, *args, **kwargs)


class NewsCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    model = Post
    template_name = 'news/news_edit.html'
    fields = ['title', 'content', 'categories']
    success_url = reverse_lazy('news_list')

    def form_valid(self, form):
        form.instance.post_type = 'NW'
        author, created = Author.objects.get_or_create(user=self.request.user)
        form.instance.author = author
        return super().form_valid(form)


class NewsUpdate(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    model = Post
    template_name = 'news/news_edit.html'
    fields = ['title', 'content', 'categories']
    success_url = reverse_lazy('news_list')


class NewsDelete(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, DeleteView):
    permission_required = 'news.delete_post'
    model = Post
    template_name = 'news/news_delete.html'
    success_url = reverse_lazy('news_list')


class ArticleCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    model = Post
    template_name = 'news/article_edit.html'
    fields = ['title', 'content', 'categories']
    success_url = reverse_lazy('article_list')

    def form_valid(self, form):
        form.instance.post_type = 'AR'
        author, created = Author.objects.get_or_create(user=self.request.user)
        form.instance.author = author
        return super().form_valid(form)


class ArticleUpdate(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    model = Post
    template_name = 'news/article_edit.html'
    fields = ['title', 'content', 'categories']
    success_url = reverse_lazy('article_list')


class ArticleDelete(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, DeleteView):
    permission_required = 'news.delete_post'
    model = Post
    template_name = 'news/article_delete.html'
    success_url = reverse_lazy('article_list')


@login_required
def become_author(request):
    authors_group, created = Group.objects.get_or_create(name='authors')
    common_group, created = Group.objects.get_or_create(name='common')

    request.user.groups.add(authors_group)
    if common_group in request.user.groups.all():
        request.user.groups.remove(common_group)

    messages.success(request, 'Поздравляем! Теперь вы автор и можете создавать новости и статьи.')
    return redirect('news_list')


@login_required
def profile(request):
    return render(request, 'news/profile.html')
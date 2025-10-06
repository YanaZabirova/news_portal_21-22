from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django_filters.views import FilterView
from .models import Post, Author, Category, Subscription
from .filters import NewsFilter
from .tasks import send_notifications, send_welcome_email
from .forms import NewsForm, ArticleForm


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
        context['news_count'] = Post.objects.filter(post_type='NW').count()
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


class NewsSearch(FilterView):
    model = Post
    template_name = 'news/news_search.html'
    context_object_name = 'news'
    filterset_class = NewsFilter
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.filter(post_type='NW').order_by('-created_at')


class AuthorRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.author.user != request.user:
            raise PermissionDenied("Вы можете редактировать только свои записи")
        return super().dispatch(request, *args, **kwargs)


class NewsCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    model = Post
    form_class = NewsForm
    template_name = 'news/news_edit.html'
    success_url = reverse_lazy('news_list')

    def form_valid(self, form):
        form.instance.post_type = 'NW'
        author, created = Author.objects.get_or_create(user=self.request.user)
        form.instance.author = author

        response = super().form_valid(form)

        # СИНХРОННАЯ отправка уведомлений
        self.send_sync_notifications(self.object)

        return response

    def send_sync_notifications(self, post):
        """СИНХРОННАЯ отправка уведомлений после создания новости"""
        categories = post.categories.all()
        subscribers_emails = []

        for category in categories:
            subscriptions = Subscription.objects.filter(category=category)
            for subscription in subscriptions:
                if subscription.user.email:
                    subscribers_emails.append(subscription.user.email)

        if subscribers_emails:
            unique_emails = list(set(subscribers_emails))
            print(f"📧 СИНХРОННО отправляем уведомления для новости: {post.title}")
            print(f"   Получатели: {len(unique_emails)} подписчиков")

            # СИНХРОННЫЙ вызов вместо асинхронного
            send_notifications(
                preview=post.preview(),
                pk=post.pk,
                title=post.title,
                subscribers_emails=unique_emails
            )


class NewsUpdate(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    model = Post
    form_class = NewsForm
    template_name = 'news/news_edit.html'
    success_url = reverse_lazy('news_list')


class NewsDelete(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, DeleteView):
    permission_required = 'news.delete_post'
    model = Post
    template_name = 'news/news_delete.html'
    success_url = reverse_lazy('news_list')


class ArticleCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'news.add_post'
    model = Post
    form_class = ArticleForm
    template_name = 'news/article_edit.html'
    success_url = reverse_lazy('article_list')

    def form_valid(self, form):
        form.instance.post_type = 'AR'
        author, created = Author.objects.get_or_create(user=self.request.user)
        form.instance.author = author

        response = super().form_valid(form)

        # СИНХРОННАЯ отправка уведомлений
        self.send_sync_notifications(self.object)

        return response

    def send_sync_notifications(self, article):
        """СИНХРОННАЯ отправка уведомлений после создания статьи"""
        categories = article.categories.all()
        subscribers_emails = []

        for category in categories:
            subscriptions = Subscription.objects.filter(category=category)
            for subscription in subscriptions:
                if subscription.user.email:
                    subscribers_emails.append(subscription.user.email)

        if subscribers_emails:
            unique_emails = list(set(subscribers_emails))
            print(f"📧 СИНХРОННО отправляем уведомления для статьи: {article.title}")
            print(f"   Получатели: {len(unique_emails)} подписчиков")

            # СИНХРОННЫЙ вызов вместо асинхронного
            send_notifications(
                preview=article.preview(),
                pk=article.pk,
                title=article.title,
                subscribers_emails=unique_emails
            )


class ArticleUpdate(LoginRequiredMixin, PermissionRequiredMixin, AuthorRequiredMixin, UpdateView):
    permission_required = 'news.change_post'
    model = Post
    form_class = ArticleForm
    template_name = 'news/article_edit.html'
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

    # Создаем автора если не существует
    Author.objects.get_or_create(user=request.user)

    messages.success(request, '🎉 Поздравляем! Теперь вы автор и можете создавать новости и статьи.')
    return redirect('news_list')


@login_required
def profile(request):
    # Статистика пользователя
    user_news_count = Post.objects.filter(author__user=request.user, post_type='NW').count()
    user_articles_count = Post.objects.filter(author__user=request.user, post_type='AR').count()
    user_subscriptions_count = Subscription.objects.filter(user=request.user).count()

    return render(request, 'news/profile.html', {
        'user_news_count': user_news_count,
        'user_articles_count': user_articles_count,
        'user_subscriptions_count': user_subscriptions_count,
    })


@login_required
def subscribe_category(request, category_id):
    """Подписаться на категорию"""
    category = get_object_or_404(Category, id=category_id)

    subscription, created = Subscription.objects.get_or_create(
        user=request.user,
        category=category
    )

    if created:
        messages.success(request, f'✅ Вы подписались на категорию "{category.name}"')
    else:
        messages.info(request, f'ℹ️ Вы уже подписаны на категорию "{category.name}"')

    return redirect('category_list')


@login_required
def unsubscribe_category(request, category_id):
    """Отписаться от категории"""
    category = get_object_or_404(Category, id=category_id)

    try:
        subscription = Subscription.objects.get(user=request.user, category=category)
        subscription.delete()
        messages.success(request, f'✅ Вы отписались от категории "{category.name}"')
    except Subscription.DoesNotExist:
        messages.error(request, f'❌ Вы не подписаны на категорию "{category.name}"')

    return redirect('category_list')


@login_required
def category_list(request):
    """Список категорий с возможностью подписки"""
    categories = Category.objects.all()
    user_subscriptions = Subscription.objects.filter(user=request.user).values_list('category_id', flat=True)

    return render(request, 'news/category_list.html', {
        'categories': categories,
        'user_subscriptions': user_subscriptions
    })


@login_required
def my_subscriptions(request):
    """Мои подписки"""
    subscriptions = Subscription.objects.filter(user=request.user).select_related('category')

    return render(request, 'news/my_subscriptions.html', {
        'subscriptions': subscriptions
    })
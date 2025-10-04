import django_filters
from django import forms
from .models import Post

class PostFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Название',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    author__user__username = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Имя автора',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    created_at = django_filters.DateFilter(
        lookup_expr='gt',
        label='Позже даты',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )

    class Meta:
        model = Post
        fields = ['title', 'author__user__username', 'created_at']
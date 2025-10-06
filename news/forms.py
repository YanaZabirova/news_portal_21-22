from django import forms
from .models import Post
from allauth.account.forms import SignupForm
from django.contrib.auth.models import Group
from .tasks import send_welcome_email


class NewsForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'categories']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Заголовок новости'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Текст новости', 'rows': 10}),
            'categories': forms.SelectMultiple(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': 'Заголовок',
            'content': 'Текст новости',
            'categories': 'Категории',
        }


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'categories']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Заголовок статьи'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Текст статьи', 'rows': 15}),
            'categories': forms.SelectMultiple(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': 'Заголовок',
            'content': 'Текст статьи',
            'categories': 'Категории',
        }


class CommonSignupForm(SignupForm):
    def save(self, request):
        user = super(CommonSignupForm, self).save(request)

        # Добавляем в группу common
        common_group = Group.objects.get_or_create(name='common')[0]
        common_group.user_set.add(user)

        # Создаем запись автора
        from .models import Author
        Author.objects.get_or_create(user=user)

        # СИНХРОННАЯ отправка приветственного письма
        print(f"📧 СИНХРОННО отправляем приветственное письмо для {user.username}")
        send_welcome_email(user.email, user.username)

        return user
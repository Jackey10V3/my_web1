# blog/forms.py
from .models import Post,Profile
from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'tags']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control','required':True}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'tags': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'content': forms.Textarea(attrs={
                'rows': 15,
                'placeholder': '# 标题\n\n请输入 Markdown 内容...\n\n- 列表\n- **加粗**\n- [链接](https://example.com)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 为 category 添加图标显示（前端处理）
        self.fields['category'].empty_label = "请选择分类"

class UserLoginForm(AuthenticationForm):
    remember_me = forms.BooleanField(required=False, initial=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['password'].widget.attrs.update({'class': 'form-control'})


class RegisterForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="用户名",
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '请输入用户名'
        })
    )
    email = forms.EmailField(
        label="邮箱",
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '请输入邮箱'
        })
    )
    verification_code = forms.CharField(
        max_length=6,
        label="验证码",
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '请输入6位验证码'
        })
    )
    password1 = forms.CharField(
        label="密码",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '请输入密码'
        })
    )
    password2 = forms.CharField(
        label="确认密码",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': '请再次输入密码'
        })
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise ValidationError("该用户名已被注册")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise ValidationError("该邮箱已被注册")
        return email

    def clean_verification_code(self):
        code = self.cleaned_data['verification_code']
        # 从 session 获取正确验证码
        request = self.request
        stored_code = request.session.get('register_verification_code')
        email = self.cleaned_data.get('email')
        stored_email = request.session.get('register_email_for_code')

        if not stored_code or not stored_email or stored_email != email:
            raise ValidationError("请先获取验证码")
        if code != stored_code:
            raise ValidationError("验证码错误")
        return code

    def clean(self):
        cleaned_data = super().clean()
        pwd1 = cleaned_data.get('password1')
        pwd2 = cleaned_data.get('password2')
        if pwd1 and pwd2 and pwd1 != pwd2:
            raise ValidationError("两次密码不一致")
        return cleaned_data

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password1']
        )
        return user

class AvatarUploadForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar']
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }


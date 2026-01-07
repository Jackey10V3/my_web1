from django.urls import path
from . import views
from django.contrib.auth import views as auth_views  # ← 关键：导入认证视图
from .forms import UserLoginForm

app_name = 'blog'
urlpatterns = [
    path('', views.index, name=''),
    path('post/<int:post_id>', views.post_detail, name='post_detail'),
    path('post/new', views.post_create, name='prst_create'),
    path('login/', auth_views.LoginView.as_view(
        template_name='login.html',
        authentication_form=UserLoginForm,  # ← 使用自定义表单
        redirect_authenticated_user=True
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(
        next_page='/'  # 退出后跳回首页
    ), name='logout'),
    path('accounts/profile/', views.profile, name='profile'),  # 👈 新增
    path('register/', views.register, name='register'),
    path('send-code/', views.send_code, name='send_code'),  # 新增\
# blog_method/urls.py
    path('upload-avatar/', views.upload_avatar, name='upload_avatar'),
]
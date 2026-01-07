# blog_method/urls.py
from django.urls import path
from . import views

app_name = 'blog_method'

urlpatterns = [
    path('upload-image/', views.upload_image, name='upload_image'),
    path('new/', views.PostCreateView.as_view(), name='post_create'),
    path('', views.PostListView.as_view(), name='post_list'),  # ← 关键！name='post_list'
    path('<int:pk>/edit/', views.post_edit, name='post_edit'),
    path('<slug:slug>/', views.PostDetailView.as_view(), name='post_detail'),
    path('upload-image/', views.upload_image, name='upload_image'),
]
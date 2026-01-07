from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, UpdateView
from blog.models import Post
from blog.forms import PostForm
from django.views.generic import ListView
from django.views.generic import DetailView
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
from PIL import Image
import os


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog_method/post_form.html'
    success_url = reverse_lazy('blog_method:post_list')  # 假设你有 post_list 页面

    def form_valid(self, form):
        form.instance.author = self.request.user  # 自动设置作者
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog_method/post_form.html'
    success_url = reverse_lazy('blog_method:post_list')

    def get_queryset(self):
        # 只允许作者编辑自己的文章
        return self.model.objects.filter(author=self.request.user)

class PostListView(ListView):
    model = Post
    template_name = 'blog_method/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10  # 可选：分页

    def get_queryset(self):
        # 只返回当前用户的已发布文章（可选加 is_published=True）
        return Post.objects.filter(
            author=self.request.user,
            is_published=True
        ).order_by('-created_at')

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog_method/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        # 只允许查看当前用户发布的文章（可选）
        return Post.objects.filter(author=self.request.user, is_published=True)


@login_required
def upload_image(request):
    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']

        # 安全检查：只允许图片
        if not image.content_type.startswith('image/'):
            return JsonResponse({'error': '只允许上传图片'}, status=400)

        # 可选：限制大小（例如 5MB）
        if image.size > 5 * 1024 * 1024:  # 5MB
            return JsonResponse({'error': '图片不能超过 5MB'}, status=400)

        # 使用 Pillow 打开并压缩
        try:
            pil_img = Image.open(image)
            pil_img.thumbnail((800, 800))  # 最大宽高 800px

            # 创建一个新的 BytesIO 对象保存压缩后的图片
            from io import BytesIO
            buffer = BytesIO()
            pil_img.save(buffer, format=pil_img.format)
            file_data = buffer.getvalue()

            # 保存到 media/post_images/
            folder = 'post_images'
            filename = os.path.join(folder, image.name)
            if not os.path.exists(os.path.dirname(os.path.join(settings.MEDIA_ROOT, filename))):
                os.makedirs(os.path.dirname(os.path.join(settings.MEDIA_ROOT, filename)), exist_ok=True)
            with open(os.path.join(settings.MEDIA_ROOT, filename), 'wb') as f:
                f.write(file_data)

            url = settings.MEDIA_URL + filename
            return JsonResponse({'url': url})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': '无效请求'}, status=400)


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # 🔒 权限检查：只有作者可以编辑
    if post.author != request.user:
        messages.info(request, "你没有权限编辑这篇文章。")
        return redirect('blog_method:post_detail', slug=post.slug)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "文章已成功更新！")
            return redirect('blog_method:post_detail', slug=post.slug)
    else:
        form = PostForm(instance=post)

    return render(request, 'blog_method/post_form.html', {
        'form': form,
        'post': post,
        'editing': True
    })
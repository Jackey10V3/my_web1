import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required  # 可选：限制登录才能发
from django.http import Http404  # ✅ 明确导入
from django.shortcuts import render
from .forms import RegisterForm
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .utils import generate_code, send_verification_code
from django.contrib.auth.models import User
from django.shortcuts import redirect
from .forms import AvatarUploadForm
from .models import Post, Category,Profile

def index(request):
    # 获取所有分类（用于侧边栏）
    categories = Category.objects.all()

    # 获取筛选参数
    category_slug = request.GET.get('category')

    if category_slug:
        posts = Post.objects.filter(category__slug=category_slug).select_related('category')
    else:
        posts = Post.objects.all().select_related('category')

    context = {
        'posts': posts,
        'categories': categories,
        'selected_category': category_slug,
    }
    return render(request, 'index.html', context)

def post_detail(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        raise Http404("文章不存在")  # ✅ 使用 Http404
    return render(request, 'post_detail.html', {'post': post})

def post_create(request):
    return None


def profile(request):
    profile_obj, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        avatar = request.FILES.get('avatar')
        if avatar:
            # 可选：验证文件类型
            if not avatar.name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                return render(request, 'profile.html', {
                    'form': {'avatar': {'errors': ['仅支持 PNG、JPG、GIF 格式']}},
                })
            profile_obj.avatar = avatar
            profile_obj.save()
            return redirect('blog:profile')  # 刷新页面显示新头像

    # GET 请求：渲染页面
    return render(request, 'profile.html')




def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        form.request = request  # 传入 request 供表单验证验证码
        if form.is_valid():
            form.save()
            messages.success(request, f"账号 {form.cleaned_data['username']} 创建成功！请登录。")
            return redirect('blog:login')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


@csrf_exempt
@require_http_methods(["POST"])
def send_code(request):
    try:
        data = json.loads(request.body)
        email = data.get('email')
        if not email:
            return JsonResponse({'error': '邮箱不能为空'}, status=400)

        # 检查邮箱是否已被注册
        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': '该邮箱已被注册'}, status=400)

        code = generate_code()
        send_verification_code(email, code)

        # 存入 session（5分钟过期）
        request.session['register_verification_code'] = code
        request.session['register_email_for_code'] = email
        request.session.set_expiry(300)  # 5分钟

        return JsonResponse({'message': '验证码已发送，请查收邮箱'})
    except Exception as e:
        return JsonResponse({'error': '发送失败，请稍后重试'}, status=500)


@login_required
def upload_avatar(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = AvatarUploadForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('blog_method:post_list')  # 或重定向到个人主页
    else:
        form = AvatarUploadForm(instance=profile)

    return render(request, 'upload_avatar.html', {'form': form})
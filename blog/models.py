# blog/models.py
from django.contrib.auth.models import User
from pypinyin import lazy_pinyin, Style
import markdown
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import re


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField("分类名", max_length=50, unique=True)
    icon = models.CharField("图标", max_length=10, default="", blank=True)  # 存储 emoji 或 icon 字符
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(unique=False,default="")  # ← 这个字段存在
    def __str__(self):
        return f"{self.icon} {self.name}"  # 显示为 "<> Django"

    class Meta:
        verbose_name = "分类"
        verbose_name_plural = "分类"

class Post(models.Model):
    title = models.CharField("标题", max_length=200)
    slug = models.SlugField("URL标识", unique=True, blank=True)  # 允许为空，但要唯一
    content = models.TextField("内容")
    tags = models.ManyToManyField(Tag, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    is_published = models.BooleanField("已发布", default=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    cover_image = models.ImageField(upload_to='post_covers/', null=True, blank=True)

    def _get_unique_slug(self):
        """生成唯一且 URL 安全的 slug"""
        # 中文转拼音（普通风格，不带声调）
        pinyin_list = lazy_pinyin(self.title, style=Style.NORMAL)

        # 拼接成基础 slug，并转为小写
        base_slug = '-'.join(pinyin_list).lower()

        # 关键改进：清洗非法字符！
        # 只保留字母、数字、连字符、下划线
        base_slug = re.sub(r'[^a-z0-9\-_]', '-', base_slug)

        # 合并多个连续的连字符为一个
        base_slug = re.sub(r'-+', '-', base_slug)

        # 去掉首尾的连字符
        base_slug = base_slug.strip('-')

        # 如果清洗后为空或只剩连字符，fallback 到默认值
        if not base_slug:
            base_slug = 'post'

        # 确保唯一性
        slug = base_slug
        counter = 1
        while Post.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        return slug

    def get_html_content(self):
        return markdown.markdown(
            self.content,
            extensions=[
                'pymdownx.superfences',  # ✅ 自动生成 <code class="language-python">
                'tables',
                'nl2br'
            ]
        )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._get_unique_slug()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "文章"
        verbose_name_plural = "文章"
        ordering = ['-created_at']

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField("昵称", max_length=80)
    email = models.EmailField("邮箱")
    content = models.TextField("评论")
    created_at = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)


class Profile(models.Model):           #用户文件
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True,max_length=255)
    def __str__(self):
        return f"{self.user.username} 的资料"

# 自动创建 Profile
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


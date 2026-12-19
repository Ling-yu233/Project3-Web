from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import BlogPostForm

from .models import BlogPost


def index(request):
    """公开展示所有文章，沿用模型的默认时间顺序。"""

    # 查询全部博客文章及其作者信息
    posts = BlogPost.objects.select_related("owner")

    # 将查询结果传递给首页模板
    return render(request, "blogs/index.html", {"posts": posts})


@login_required
@require_http_methods(["GET", "POST"])
def new_post(request):
    """新建文章，自动关联当前用户。"""
    form = BlogPostForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        return redirect("blogs:index")
    return render(request, "blogs/new_post.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def edit_post(request, post_id):
    """仅作者能打开编辑页或提交修改。"""
    post = get_object_or_404(BlogPost, pk=post_id, owner=request.user)
    form = BlogPostForm(
        request.POST if request.method == "POST" else None, instance=post
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("blogs:index")
    return render(request, "blogs/edit_post.html", {"form": form})

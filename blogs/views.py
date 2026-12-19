from django.shortcuts import render

from .models import BlogPost


def index(request):
    """公开展示所有文章，沿用模型的默认时间顺序。"""

    # 查询全部博客文章及其作者信息
    posts = BlogPost.objects.select_related("owner")

    # 将查询结果传递给首页模板
    return render(request, "blogs/index.html", {"posts": posts})

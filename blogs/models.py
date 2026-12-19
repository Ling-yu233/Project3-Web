from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    """一篇由用户发布的博客文章。"""

    # 文章标题
    title = models.CharField("标题", max_length=200)

    # 文章正文
    text = models.TextField("正文")

    # 文章发布时间
    date_added = models.DateTimeField(
        "发布时间",
        auto_now_add=True
    )

    # 文章所属用户
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="作者",
    )

    class Meta:
        # 按发布时间排序，时间相同时按文章编号排序
        ordering = ["date_added", "id"]
        verbose_name = "博客文章"
        verbose_name_plural = "博客文章"

    def __str__(self):
        """返回文章标题作为对象的字符串表示。"""
        return self.title

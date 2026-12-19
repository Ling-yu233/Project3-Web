from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import BlogPost


class BlogPostTests(TestCase):
    """博客文章模型测试。"""

    def test_create_post(self):
        """验证文章创建、作者关联和时间记录功能。"""

        # 创建测试用户
        user = get_user_model().objects.create_user(
            username="alice"
        )

        # 创建测试文章
        post = BlogPost.objects.create(
            title="第一篇博客",
            text="测试正文",
            owner=user
        )

        # 从数据库重新读取记录
        post.refresh_from_db()

        # 验证文章数据
        self.assertEqual(str(post), "第一篇博客")
        self.assertEqual(post.text, "测试正文")
        self.assertEqual(post.owner, user)
        self.assertIsNotNone(post.date_added)
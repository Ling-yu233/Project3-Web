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

class HomePageTests(TestCase):
    """博客首页功能测试。"""

    def test_empty_home(self):
        """没有文章时应当显示提示信息。"""

        self.assertContains(
            self.client.get("/"),
            "暂无文章。"
        )

    def test_public_posts_in_time_order(self):
        """验证游客访问、不同作者文章展示及时间排序。"""

        from datetime import timedelta

        # 创建两个测试用户
        alice = get_user_model().objects.create_user(
            username="alice"
        )

        bob = get_user_model().objects.create_user(
            username="bob"
        )

        # 创建两篇不同作者的文章
        later = BlogPost.objects.create(
            title="晚发文章",
            text="正文甲",
            owner=alice
        )

        early = BlogPost.objects.create(
            title="早发文章",
            text="正文乙",
            owner=bob
        )

        # 调整发布时间，使其与文章创建编号顺序不同
        BlogPost.objects.filter(pk=early.pk).update(
            date_added=later.date_added - timedelta(days=1)
        )

        # 模拟未登录游客访问首页
        response = self.client.get("/")

        # 验证页面正常返回
        self.assertEqual(response.status_code, 200)

        # 验证两位作者的文章均可访问
        for word in ["alice", "bob", "正文甲", "正文乙"]:
            self.assertContains(response, word)

        # 验证发布时间排序
        html = response.content.decode()

        self.assertLess(
            html.index("早发文章"),
            html.index("晚发文章")
        )
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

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


class PostFormTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.alice = User.objects.create_user(username="alice")
        self.bob = User.objects.create_user(username="bob")
        self.post = BlogPost.objects.create(
            title="原标题", text="原正文", owner=self.alice
        )
        self.new = reverse("blogs:new_post")
        self.edit = reverse("blogs:edit_post", args=[self.post.pk])
        self.payload = {"title": "新标题", "text": "新正文", "owner": self.bob.pk}

    def test_guest_cannot_write(self):
        home = self.client.get("/")
        self.assertContains(home, "原标题")
        self.assertNotContains(home, self.new)
        self.assertNotContains(home, self.edit)
        for url in (self.new, self.edit):
            self.assertEqual(self.client.get(url).status_code, 302)
            self.assertEqual(self.client.post(url, self.payload).status_code, 302)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "原标题")

    def test_publish_uses_current_user(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get("/"), self.new)
        self.assertTemplateUsed(self.client.get(self.new), "blogs/new_post.html")
        response = self.client.post(self.new, self.payload)
        self.assertRedirects(response, reverse("blogs:index"))
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertEqual(BlogPost.objects.get(title="新标题").owner, self.alice)

    def test_owner_updates_same_post(self):
        self.client.force_login(self.alice)
        self.assertContains(self.client.get("/"), self.edit)
        self.assertContains(self.client.get(self.edit), "原正文")
        published_at = self.post.date_added
        response = self.client.post(self.edit, self.payload)
        self.assertRedirects(response, reverse("blogs:index"))
        self.post.refresh_from_db()
        self.assertEqual(BlogPost.objects.count(), 1)
        self.assertEqual(self.post.title, "新标题")
        self.assertEqual(self.post.text, "新正文")
        self.assertEqual(self.post.owner, self.alice)
        self.assertEqual(self.post.date_added, published_at)

    def test_non_owner_cannot_edit(self):
        self.client.force_login(self.bob)
        home = self.client.get("/")
        self.assertContains(home, "原正文")
        self.assertNotContains(home, self.edit)
        self.assertEqual(self.client.get(self.edit).status_code, 404)
        self.assertEqual(self.client.post(self.edit, self.payload).status_code, 404)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "原标题")
        self.assertEqual(self.post.text, "原正文")

    def test_invalid_input_does_not_save(self):
        self.client.force_login(self.alice)
        for url in (self.new, self.edit):
            for invalid in ({"title": " ", "text": "正文"},
                            {"title": "标题", "text": " "},
                            {"title": "长" * 201, "text": "正文"}):
                response = self.client.post(url, invalid)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].errors)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "原标题")

    def test_csrf_is_required(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.alice)
        for url in (self.new, self.edit):
            self.assertContains(client.get(url), "csrfmiddlewaretoken")
            self.assertEqual(client.post(url, self.payload).status_code, 403)

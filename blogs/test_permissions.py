"""第八阶段：公开阅读、登录发布和仅作者编辑的验收测试。"""

from secrets import token_urlsafe
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import BlogPost


class PostPermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.password = token_urlsafe(24)
        cls.alice = User.objects.create_user(username="Alice", password=cls.password)
        cls.bob = User.objects.create_user(username="Bob", password=cls.password)
        cls.first = BlogPost.objects.create(title="甲", text="甲的正文", owner=cls.alice)
        cls.second = BlogPost.objects.create(title="乙", text="乙的正文", owner=cls.bob)
        cls.home = reverse("blogs:index")
        cls.new = reverse("blogs:new_post")
        cls.edit_a = reverse("blogs:edit_post", args=[cls.first.pk])
        cls.edit_b = reverse("blogs:edit_post", args=[cls.second.pk])
        cls.login = reverse("accounts:login")

    def snapshot(self):
        """记录每篇文章的全部数据库字段，验证被拒请求无副作用。"""
        return list(BlogPost.objects.order_by("pk").values())

    def test_public_read_and_owner_links(self):
        """三种身份都能读到两篇文章，编辑入口只对各自作者可见。"""
        for user, allowed in [(None, None), (self.alice, self.edit_a), (self.bob, self.edit_b)]:
            with self.subTest(user=user):
                client = Client()
                if user:
                    client.force_login(user)
                page = client.get(self.home)
                for text in ["甲的正文", "乙的正文"]:
                    self.assertContains(page, text)
                for url in (self.edit_a, self.edit_b):
                    self.assertContains(page, f'href="{url}"', count=int(url == allowed))

    def test_guest_redirects_to_front_login(self):
        """游客有合法 CSRF 令牌也必须先登录，且跳转保留原地址。"""
        client = Client(enforce_csrf_checks=True)
        client.get(self.login)
        before = self.snapshot()
        for url in (self.new, self.edit_a):
            data = {"title": "访客", "text": "访客内容",
                    "csrfmiddlewaretoken": client.cookies["csrftoken"].value}
            for response in (client.get(url), client.post(url, data)):
                self.assertRedirects(response, f"{self.login}?next={url}")
        self.assertEqual(self.snapshot(), before)

    def test_non_author_stopped_before_form(self):
        """Bob 提交有效令牌仍被拒绝，GET 和 POST 都不能构造文章表单。"""
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.bob)
        client.get(self.new)
        data = {"title": "尝试修改", "text": "新内容",
                "csrfmiddlewaretoken": client.cookies["csrftoken"].value}
        before = self.snapshot()
        with patch("blogs.views.BlogPostForm") as form:
            self.assertEqual(client.get(self.edit_a).status_code, 404)
            self.assertEqual(client.post(self.edit_a, data).status_code, 404)
            form.assert_not_called()
        self.assertEqual(self.snapshot(), before)

    def test_permission_after_login_redirect(self):
        """同一编辑地址登录后重新判断身份，Alice 能打开，Bob 收到 404。"""
        for username, expected in [("Alice", 200), ("Bob", 404)]:
            with self.subTest(username=username):
                client = Client(enforce_csrf_checks=True)
                page = client.get(self.edit_a, follow=True)
                self.assertEqual(page.context["next"], self.edit_a)
                response = client.post(self.login, {
                    "username": username, "password": self.password,
                    "next": page.context["next"],
                    "csrfmiddlewaretoken": client.cookies["csrftoken"].value,
                }, follow=True)
                self.assertEqual(response.redirect_chain, [(self.edit_a, 302)])
                self.assertEqual(response.status_code, expected)

    def test_author_publish_edit_and_logout(self):
        """同一会话发布、编辑和退出后，文章应公开可读，编辑需再登录。"""
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.alice)
        client.get(self.new)
        token = client.cookies["csrftoken"].value
        data = {"title": "阶段演示", "text": "初稿", "csrfmiddlewaretoken": token}
        self.assertRedirects(client.post(self.new, data), self.home)
        post = BlogPost.objects.get(title="阶段演示")
        edit = reverse("blogs:edit_post", args=[post.pk])
        self.assertEqual(post.owner, self.alice)
        original_time = post.date_added
        self.assertContains(client.get(edit), "初稿")
        data["text"] = "修改后的正文"
        self.assertRedirects(client.post(edit, data), self.home)
        post.refresh_from_db()
        self.assertEqual(post.text, data["text"])
        self.assertEqual(post.owner, self.alice)
        self.assertEqual(post.date_added, original_time)
        self.assertEqual(BlogPost.objects.count(), 3)
        logout = reverse("accounts:logout")
        self.assertRedirects(client.post(logout, {"csrfmiddlewaretoken": token}), self.home)
        self.assertContains(client.get(self.home), data["text"])
        self.assertRedirects(client.get(edit), f"{self.login}?next={edit}")

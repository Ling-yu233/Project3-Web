from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class JournalPageTests(TestCase):
    def setUp(self):
        self.author = get_user_model().objects.create_user(username="reader")
        self.home = reverse("blogs:index")
        self.new = reverse("blogs:new_post")

    def test_directory_targets_and_plain_text(self):
        """目录能定位到对应文章，标题与正文保持为纯文本。"""
        post = BlogPost.objects.create(
            owner=self.author, title="<b>标题</b>", text="<em>正文</em>"
        )
        page = self.client.get(self.home)
        self.assertContains(page, f'href="#post-{post.pk}"')
        self.assertContains(page, f'id="post-{post.pk}"', count=1)
        self.assertContains(page, "&lt;b&gt;标题&lt;/b&gt;")
        self.assertContains(page, "&lt;em&gt;正文&lt;/em&gt;")

    def test_success_messages_only_once(self):
        self.client.force_login(self.author)
        data = {"title": "星球", "text": "第一稿"}
        self.assertContains(self.client.post(self.new, data, follow=True), "文章已发布。")
        self.assertNotContains(self.client.get(self.home), "文章已发布。")
        edit = reverse("blogs:edit_post", args=[BlogPost.objects.get().pk])
        data["text"] = "第二稿"
        self.assertContains(self.client.post(edit, data, follow=True), "修改已保存。")

    def test_missing_or_inaccessible_edit_has_same_page(self):
        """错误提示不泄露文章内容。"""
        post = BlogPost.objects.create(owner=self.author, title="草稿", text="文章正文")
        self.client.force_login(get_user_model().objects.create_user(username="another"))
        for pk in (post.pk, post.pk + 1):
            page = self.client.get(reverse("blogs:edit_post", args=[pk]))
            self.assertTemplateUsed(page, "404.html")
            self.assertContains(page, "页面不可用", status_code=404)
            self.assertNotContains(page, "文章正文", status_code=404)

    def test_editor_keeps_input_on_error(self):
        self.client.force_login(self.author)
        page = self.client.post(self.new, {"title": "", "text": "保留这段正文"})
        self.assertContains(page, "保留这段正文")
        self.assertContains(page, "errorlist")
        self.assertFalse(BlogPost.objects.exists())

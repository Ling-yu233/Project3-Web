from secrets import token_urlsafe

from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from blogs.models import BlogPost


class AccountTests(TestCase):
    def setUp(self):
        self.home = reverse("blogs:index")
        self.register = reverse("accounts:register")
        self.login = reverse("accounts:login")
        self.logout = reverse("accounts:logout")
        self.new = reverse("blogs:new_post")
        password = token_urlsafe(24)
        self.credentials = {"username": "alice", "password": password}
        self.signup = {"username": "alice", "password1": password, "password2": password}

    def test_register_and_publish(self):
        self.assertContains(self.client.get(self.home), self.register)
        response = self.client.post(self.register, self.signup, follow=True)
        self.assertRedirects(response, self.home)
        user = get_user_model().objects.get(username="alice")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password(self.credentials["password"]))
        self.assertContains(response, "你好，alice")
        self.assertNotContains(response, reverse("admin:index"))
        self.assertContains(response, self.new)
        self.client.post(self.new, {"title": "第一篇", "text": "学习笔记"})
        self.assertEqual(BlogPost.objects.get().owner, user)

    def test_reject_invalid_signup(self):
        for fields in ({"password2": "different"}, {"password1": "123", "password2": "123"}):
            response = self.client.post(self.register, {**self.signup, **fields})
            self.assertTrue(response.context["form"].errors)
        self.assertFalse(get_user_model().objects.exists())
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_duplicate_username(self):
        get_user_model().objects.create_user(**self.credentials)
        response = self.client.post(self.register, self.signup)
        self.assertIn("username", response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_login_returns_to_publish(self):
        get_user_model().objects.create_user(**self.credentials)
        response = self.client.get(self.new, follow=True)
        self.assertRedirects(response, f"{self.login}?next={self.new}")
        self.assertContains(response, f'name="next" value="{self.new}"')
        result = self.client.post(self.login, {**self.credentials, "next": self.new})
        self.assertRedirects(result, self.new)

    def test_wrong_password(self):
        get_user_model().objects.create_user(**self.credentials)
        response = self.client.post(self.login, {**self.credentials, "password": "wrong"})
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_logout_requires_post_and_ends_session(self):
        get_user_model().objects.create_user(**self.credentials)
        self.assertRedirects(self.client.post(self.login, self.credentials), self.home)
        self.assertEqual(self.client.get(self.logout).status_code, 405)
        self.assertIn(SESSION_KEY, self.client.session)
        response = self.client.post(self.logout, follow=True)
        self.assertRedirects(response, self.home)
        self.assertNotIn(SESSION_KEY, self.client.session)
        self.assertNotContains(response, self.new)
        self.assertRedirects(self.client.get(self.new), f"{self.login}?next={self.new}")

    def test_csrf_on_account_forms(self):
        client = Client(enforce_csrf_checks=True)
        for url in (self.register, self.login):
            self.assertContains(client.get(url), "csrfmiddlewaretoken")
            self.assertEqual(client.post(url, {}).status_code, 403)
        client.force_login(get_user_model().objects.create_user(**self.credentials))
        self.assertEqual(client.post(self.logout).status_code, 403)
        self.assertIn(SESSION_KEY, client.session)

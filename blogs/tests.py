from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.mina = users.create_user("mina")
        cls.kai = users.create_user("kai")
        cls.admin = users.create_superuser("yao", password=None)
        cls.post = BlogPost.objects.create(title="First", text="Line one\nLine two", owner=cls.mina)
        cls.read = cls.post.get_absolute_url()
        cls.edit = reverse("blogs:edit", args=[cls.post.pk])
        cls.new = reverse("blogs:new")
        cls.payload = {"title": "Revised", "text": "New text", "owner": cls.kai.pk}

    def test_public_index_and_full_text(self):
        home = self.client.get("/")
        self.assertContains(home, "Hi, I")
        self.assertContains(home, self.read)
        self.assertContains(home, timezone.localtime(self.post.date_added).strftime("%d %b %Y"))
        self.assertContains(self.client.get(self.read), "Line one<br>Line two")

    def test_time_order_and_tie_break(self):
        second = BlogPost.objects.create(title="Other", text="Other text", owner=self.kai)
        for delta, order in ((-1, [self.post, second]), (0, [second, self.post]), (1, [second, self.post])):
            BlogPost.objects.filter(pk=second.pk).update(
                date_added=self.post.date_added + timedelta(days=delta))
            self.assertEqual(list(self.client.get("/").context["posts"]), order)

    def test_guests_redirect_on_reading_form_and_saving(self):
        for url in (self.new, self.edit):
            for response in (self.client.get(url), self.client.post(url, self.payload)):
                self.assertRedirects(response, f"/accounts/login/?next={url}")
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "First")

    def test_new_form_and_owner_from_session(self):
        self.client.force_login(self.mina)
        self.assertFalse(self.client.get(self.new).context["form"].is_bound)
        result = self.client.post(self.new, self.payload, follow=True)
        self.assertEqual(BlogPost.objects.count(), 2)
        saved = BlogPost.objects.get(title="Revised")
        self.assertEqual(saved.owner, self.mina)
        self.assertRedirects(result, saved.get_absolute_url())
        self.client.get(saved.get_absolute_url())
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_prefill_and_edit_same_record(self):
        self.client.force_login(self.mina)
        initial = self.client.get(self.edit).context["form"].initial
        self.assertEqual(initial, {"title": self.post.title, "text": self.post.text})
        created = self.post.date_added
        self.assertRedirects(self.client.post(self.edit, self.payload), self.read)
        self.post.refresh_from_db()
        self.assertEqual(BlogPost.objects.count(), 1)
        self.assertEqual((self.post.title, self.post.text), ("Revised", "New text"))
        self.assertEqual((self.post.owner, self.post.date_added), (self.mina, created))
        self.assertContains(Client().get(self.read), "Revised")

    def test_other_user_can_read_but_cannot_open_or_submit_edit(self):
        self.client.force_login(self.kai)
        self.assertNotContains(self.client.get(self.read), "Edit post")
        with patch("blogs.views.BlogPostForm") as form:
            for result in (self.client.get(self.edit), self.client.post(self.edit, self.payload)):
                self.assertContains(result, "Edit denied", status_code=403)
            form.assert_not_called()
        self.post.refresh_from_db()
        self.assertEqual((self.post.title, self.post.text, self.post.owner),
                         ("First", "Line one\nLine two", self.mina))

    def test_blank_or_overlong_fields_do_not_write(self):
        self.client.force_login(self.mina)
        for url in (self.new, self.edit):
            for data in ({"title": " ", "text": "x"}, {"title": "x", "text": " "},
                         {"title": "x"*161, "text": "y"}, {}):
                self.assertTrue(self.client.post(url, data).context["form"].errors)
        self.post.refresh_from_db()
        self.assertEqual((BlogPost.objects.count(), self.post.title), (1, "First"))

    def test_duplicate_title_has_distinct_id(self):
        self.client.force_login(self.mina)
        self.client.post(self.new, {"title": "First", "text": "Separate"})
        self.client.post(self.edit, self.payload)
        self.assertEqual(BlogPost.objects.get(title="First").text, "Separate")

    def test_missing_article(self):
        self.client.force_login(self.kai)
        self.assertEqual(self.client.get("/posts/999/").status_code, 404)
        self.assertEqual(self.client.get("/posts/999/edit/").status_code, 404)

    def test_csrf_required_for_writes(self):
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.mina)
        for url in (self.new, self.edit):
            self.assertEqual(browser.post(url, self.payload).status_code, 403)

    def test_html_in_article_is_displayed_as_text(self):
        self.client.force_login(self.mina)
        self.client.post(self.edit, {"title": "<i>Title</i>", "text": "<b>literal</b>"})
        self.assertContains(self.client.get(self.read), "&lt;b&gt;literal&lt;/b&gt;")

    def test_admin_assigns_creator_and_checks_ownership(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("admin:blogs_blogpost_add"), self.payload)
        self.assertEqual(BlogPost.objects.get(title="Revised").owner, self.admin)
        url = reverse("admin:blogs_blogpost_change", args=[self.post.pk])
        self.assertEqual(self.client.post(url, self.payload).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "First")

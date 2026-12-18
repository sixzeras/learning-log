from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from .models import Entry, Topic

User = get_user_model()

class JournalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user(username="alice", password="Password-Alice+420")
        cls.bob = User.objects.create_user(username="bob", password="Password-Bob+421")
        cls.topic = Topic.objects.create(text="Основы Django", owner=cls.alice)
        cls.private_topic = Topic.objects.create(text="Записи Боба", owner=cls.bob)
        cls.entry = Entry.objects.create(topic=cls.topic, text="Моя первая запись")
        cls.private_entry = Entry.objects.create(topic=cls.private_topic, text="Личный текст Боба")

    def log_url(self, name, *args):
        return reverse(f"learning_logs:{name}", args=args)

    def test_home_and_login_are_public(self):
        self.assertContains(self.client.get(self.log_url("index")), "Учись.")
        self.assertContains(self.client.get(reverse("users:login")), "Вход")

    def test_register_signs_in(self):
        response = self.client.post(reverse("users:register"), {
            "username": "student", "password1": "Journal!Wide2026", "password2": "Journal!Wide2026",
        })
        self.assertRedirects(response, self.log_url("topics"))
        self.assertTrue(User.objects.get(username="student").check_password("Journal!Wide2026"))

    def test_reject_duplicate_and_weak_registration(self):
        for username, password in [("alice", "Journal!Wide2026"), ("student", "123")]:
            with self.subTest(username=username):
                response = self.client.post(reverse("users:register"), {
                    "username": username, "password1": password, "password2": password,
                })
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="student").exists())

    def test_login_and_post_logout(self):
        self.assertRedirects(self.client.post(reverse("users:login"), {
            "username": "alice", "password": "Password-Alice+420",
        }), self.log_url("topics"))
        self.assertEqual(self.client.get(reverse("users:logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("users:logout")), self.log_url("index"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_does_not_redirect_off_site(self):
        response = self.client.post(reverse("users:login"), {
            "username": "alice", "password": "Password-Alice+420", "next": "https://example.net/",
        })
        self.assertRedirects(response, self.log_url("topics"))

    def test_anonymous_cannot_open_private_routes(self):
        routes = [("topics",), ("new_topic",), ("topic", self.topic.pk),
                  ("new_entry", self.topic.pk), ("edit_entry", self.entry.pk)]
        for name, *ids in routes:
            with self.subTest(name=name):
                self.assertRedirects(self.client.get(self.log_url(name, *ids)),
                                     reverse("users:login") + "?next=" + self.log_url(name, *ids))

    def test_topic_list_and_search_only_include_own_topics(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.log_url("topics"))
        self.assertContains(response, self.topic.text)
        self.assertNotContains(response, self.private_topic.text)
        self.assertContains(self.client.get(self.log_url("topics"), {"q": "Боба"}), "Темы не найдены")

    def test_new_topic_owner_is_authenticated_user(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.log_url("new_topic"), {"text": "SQL", "owner": self.bob.pk})
        item = Topic.objects.get(text="SQL")
        self.assertEqual(item.owner, self.alice)
        self.assertRedirects(response, self.log_url("topic", item.pk))

    def test_topic_and_entry_forms_reject_blank_text(self):
        self.client.force_login(self.alice)
        for url in (self.log_url("new_topic"), self.log_url("new_entry", self.topic.pk),
                    self.log_url("edit_entry", self.entry.pk)):
            with self.subTest(url=url):
                self.assertTrue(self.client.post(url, {"text": " "}).context["form"].errors)
        self.assertEqual(Topic.objects.count(), 2)
        self.assertEqual(Entry.objects.count(), 2)

    def test_topic_detail_shows_own_entry(self):
        self.client.force_login(self.alice)
        response = self.client.get(self.log_url("topic", self.topic.pk))
        self.assertContains(response, self.entry.text)
        self.assertNotContains(response, self.private_entry.text)

    def test_new_entry_is_attached_to_the_topic_in_the_url(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.log_url("new_entry", self.topic.pk),
                                    {"text": "Миграции", "topic": self.private_topic.pk})
        self.assertRedirects(response, self.log_url("topic", self.topic.pk))
        self.assertEqual(Entry.objects.get(text="Миграции").topic, self.topic)

    def test_entry_changes_do_not_change_topic(self):
        self.client.force_login(self.alice)
        response = self.client.post(self.log_url("edit_entry", self.entry.pk),
                                    {"text": "Другой текст", "topic": self.private_topic.pk})
        self.assertRedirects(response, self.log_url("topic", self.topic.pk))
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.text, "Другой текст")
        self.assertEqual(self.entry.topic, self.topic)

    def test_foreign_object_returns_404_for_get_and_post(self):
        self.client.force_login(self.alice)
        for name, pk in (("topic", self.private_topic.pk), ("new_entry", self.private_topic.pk),
                         ("edit_entry", self.private_entry.pk)):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(self.log_url(name, pk)).status_code, 404)
                self.assertEqual(self.client.post(self.log_url(name, pk), {"text": "Изменение"}).status_code, 404)
        self.private_entry.refresh_from_db()
        self.assertEqual(self.private_entry.text, "Личный текст Боба")

    def test_missing_object_returns_404(self):
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(self.log_url("topic", 99999)).status_code, 404)

    def test_entry_renders_as_text(self):
        self.client.force_login(self.alice)
        Entry.objects.create(topic=self.topic, text="<b>Не HTML</b>")
        response = self.client.get(self.log_url("topic", self.topic.pk))
        self.assertContains(response, "&lt;b&gt;Не HTML&lt;/b&gt;")
        self.assertNotContains(response, "<b>Не HTML</b>")

    def test_topic_creation_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.alice)
        self.assertEqual(client.post(self.log_url("new_topic"), {"text": "Черновик"}).status_code, 403)

    def test_superuser_can_open_admin(self):
        admin = User.objects.create_superuser("journal_admin", "", "More!Random2026")
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)

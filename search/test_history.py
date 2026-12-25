from django.test import TestCase
from django.urls import reverse

from accounts import confirmation

from accounts.models import User

from .models import SearchRequest

PASSWORD = "Str0ng-pass-123"


class SearchHistoryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("hist", "hist@example.com", PASSWORD)

    def search(self, query):
        self.client.post(reverse("search:start"), {"query": query})

    def login(self, **extra):
        return self.client.post(reverse("accounts:login"), {"username": "hist", "password": PASSWORD}, **extra)

    def test_guest_search_is_saved_with_session(self):
        self.search("ноутбук")
        s = SearchRequest.objects.get()
        self.assertIsNone(s.user)
        self.assertEqual(s.session_key, self.client.session.session_key)

    def test_login_attaches_guest_searches_to_user(self):
        self.search("ноутбук")
        self.search("наушники")
        self.login()
        self.assertEqual(SearchRequest.objects.filter(user=self.user).count(), 2)

    def test_history_visible_in_cabinet_after_login(self):
        self.search("робот-пылесос")
        self.login()
        self.assertContains(self.client.get(reverse("accounts:cabinet")), "робот-пылесос")

    def test_attached_search_stays_accessible(self):
        self.search("ноутбук")
        s = SearchRequest.objects.get()
        self.login()
        self.assertEqual(self.client.get(reverse("search:results", args=[s.id])).status_code, 200)

    def test_registration_attaches_guest_searches(self):
        self.search("телевизор")
        self.client.post(reverse("accounts:register"), {
            "username": "reg", "email": "reg@example.com", "password1": PASSWORD, "password2": PASSWORD})
        token = confirmation.make_token(User.objects.get(username="reg"))
        self.client.get(reverse("accounts:confirm_email", args=[token]))
        self.assertEqual(SearchRequest.objects.get().user.username, "reg")

    def test_foreign_guest_searches_not_attached(self):
        SearchRequest.objects.create(raw_query="чужой", session_key="foreign")
        self.search("мой")
        self.login()
        self.assertIsNone(SearchRequest.objects.get(raw_query="чужой").user)

    def test_authenticated_search_is_saved_for_user(self):
        self.client.force_login(self.user)
        self.search("планшет")
        self.assertEqual(SearchRequest.objects.get().user, self.user)

    def test_transfer_message_shown(self):
        self.search("ноутбук")
        r = self.login(follow=True)
        self.assertContains(r, "Запросов перенесено в ваш аккаунт: 1")

    def test_no_message_without_guest_searches(self):
        r = self.login(follow=True)
        self.assertNotContains(r, "перенесено")

    def test_search_already_owned_is_not_reassigned(self):
        other = User.objects.create_user("other", "other@example.com", PASSWORD)
        owned = SearchRequest.objects.create(raw_query="чужой аккаунт", user=other, session_key="x")
        self.search("мой")
        self.login()
        owned.refresh_from_db()
        self.assertEqual(owned.user, other)

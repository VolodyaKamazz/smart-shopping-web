from django.conf import settings
from django.core.cache import cache
from datetime import timezone as dt_timezone

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from django.urls import reverse

from . import throttle
from .models import User

PASSWORD = "Str0ng-pass-123"


def register_data(**overrides):
    data = {"email": "ivan@example.com", "username": "ivan", "password1": PASSWORD, "password2": PASSWORD}
    data.update(overrides)
    return data


class RegistrationTests(TestCase):
    def register(self, **overrides):
        return self.client.post(reverse("accounts:register"), register_data(**overrides))

    def test_registration_creates_unconfirmed_user_and_does_not_log_in(self):
        response = self.register()
        self.assertRedirects(response, reverse("accounts:confirm_sent"), fetch_redirect_response=False)
        user = User.objects.get(email="ivan@example.com")
        self.assertFalse(user.email_confirmed)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_password_is_stored_as_pbkdf2_hash_not_plain_text(self):
        self.register()
        stored = User.objects.get(username="ivan").password
        self.assertTrue(stored.startswith("pbkdf2_sha256$"))
        self.assertNotIn(PASSWORD, stored)
        self.assertTrue(User.objects.get(username="ivan").check_password(PASSWORD))

    def test_project_uses_standard_pbkdf2_hasher(self):
        self.assertEqual(settings.PASSWORD_HASHERS, ["django.contrib.auth.hashers.PBKDF2PasswordHasher"])

    def test_email_is_saved_in_lower_case(self):
        self.register(email="  Ivan@Example.COM ")
        self.assertEqual(User.objects.get().email, "ivan@example.com")

    def confirm_all(self):
        User.objects.update(email_confirmed=True)

    def test_duplicate_email_in_other_case_is_rejected(self):
        self.register()
        self.confirm_all()
        response = self.register(username="other", email="IVAN@example.com")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "уже зарегистрирован")
        self.assertEqual(User.objects.count(), 1)

    def test_duplicate_username_in_other_case_is_rejected(self):
        self.register()
        self.confirm_all()
        response = self.register(username="IVAN", email="second@example.com")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)

    def test_password_of_minimum_length_is_accepted_without_complexity_rules(self):
        for i, password in enumerate(("12345678", "password", "ivan1234")):
            with self.subTest(password=password):
                name = f"user{i}"
                response = self.register(username=name, email=f"{name}@example.com", password1=password, password2=password)
                self.assertRedirects(response, reverse("accounts:confirm_sent"), fetch_redirect_response=False)
                self.assertTrue(User.objects.get(username=name).check_password(password))

    def test_short_password_is_rejected(self):
        for password in ("1234", "a", "1234567"):
            with self.subTest(password=password):
                response = self.register(username="shorty", email="shorty@example.com", password1=password, password2=password)
                self.assertEqual(response.status_code, 200)
                self.assertFalse(User.objects.filter(username="shorty").exists())

    def test_only_minimum_length_validator_is_enabled(self):
        names = [v["NAME"] for v in settings.AUTH_PASSWORD_VALIDATORS]
        self.assertEqual(names, ["django.contrib.auth.password_validation.MinimumLengthValidator"])

    def test_empty_password_is_rejected(self):
        self.assertEqual(self.register(password1="", password2="").status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_password_mismatch_is_rejected(self):
        response = self.register(password2="Another-pass-456")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_email_is_required(self):
        self.assertEqual(self.register(email="").status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_logged_in_user_is_redirected_from_register_page(self):
        self.client.force_login(User.objects.create_user("already", "already@example.com", PASSWORD))
        response = self.client.get(reverse("accounts:register"))
        self.assertRedirects(response, reverse("search:home"), fetch_redirect_response=False)

    def test_model_normalizes_email_for_users_created_in_code(self):
        user = User.objects.create_user("code", "Code@Example.com", PASSWORD)
        self.assertEqual(user.email, "code@example.com")


class LoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ivan", "ivan@example.com", PASSWORD)
        self.url = reverse("accounts:login")

    def login(self, login="ivan", password=PASSWORD, **extra):
        return self.client.post(self.url, {"username": login, "password": password, **extra})

    def logged_in(self):
        return "_auth_user_id" in self.client.session

    def test_login_by_username(self):
        self.assertRedirects(self.login(), reverse("search:home"), fetch_redirect_response=False)
        self.assertTrue(self.logged_in())

    def test_login_by_email_in_any_case(self):
        self.login("Ivan@EXAMPLE.com")
        self.assertTrue(self.logged_in())

    def test_wrong_password_shows_error_and_does_not_log_in(self):
        response = self.login(password="wrong")
        self.assertContains(response, "Неверный e-mail, имя пользователя или пароль")
        self.assertFalse(self.logged_in())

    def test_unknown_user_gets_the_same_message(self):
        unknown = self.login("nobody@example.com", "whatever").content.decode()
        wrong = self.login(password="wrong").content.decode()
        message = "Неверный e-mail, имя пользователя или пароль"
        self.assertIn(message, unknown)
        self.assertIn(message, wrong)

    def test_inactive_user_cannot_log_in(self):
        User.objects.filter(pk=self.user.pk).update(is_active=False)
        self.login()
        self.assertFalse(self.logged_in())

    def test_email_match_wins_over_another_users_username(self):
        owner = User.objects.create_user("bob", "b@example.com", "Other-pass-456")
        User.objects.create_user("b@example.com", "x@example.com", "Third-pass-789")
        self.login("b@example.com", "Other-pass-456")
        self.assertEqual(int(self.client.session["_auth_user_id"]), owner.pk)

    def test_redirects_to_next_page(self):
        response = self.login(next=reverse("accounts:cabinet"))
        self.assertRedirects(response, reverse("accounts:cabinet"), fetch_redirect_response=False)

    def test_external_next_is_ignored(self):
        response = self.login(next="https://evil.example/steal")
        self.assertRedirects(response, reverse("search:home"), fetch_redirect_response=False)

    def test_login_required_page_sends_to_login_with_next(self):
        response = self.client.get(reverse("accounts:cabinet"))
        self.assertRedirects(response, f"{self.url}?next={reverse('accounts:cabinet')}", fetch_redirect_response=False)

    def test_logged_in_user_is_redirected_from_login_page(self):
        self.login()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_account_is_locked_after_repeated_failures_even_with_right_password(self):
        for _ in range(throttle.MAX_FAILURES):
            self.login(password="wrong")
        response = self.login()
        self.assertContains(response, "Слишком много неудачных попыток")
        self.assertFalse(self.logged_in())

    def test_lock_applies_to_login_not_to_other_accounts(self):
        User.objects.create_user("petr", "petr@example.com", "Petr-pass-456")
        for _ in range(throttle.MAX_FAILURES):
            self.login(password="wrong")
        self.login("petr", "Petr-pass-456")
        self.assertTrue(self.logged_in())

    def test_successful_login_resets_failure_counter(self):
        for _ in range(throttle.MAX_FAILURES - 1):
            self.login(password="wrong")
        self.login()
        self.client.logout()
        for _ in range(throttle.MAX_FAILURES - 1):
            self.login(password="wrong")
        self.login()
        self.assertTrue(self.logged_in())

    def test_failures_are_counted_regardless_of_login_case(self):
        for login in ("ivan", "IVAN", "Ivan", "iVan", " ivan "):
            self.login(login, "wrong")
        self.assertContains(self.login(), "Слишком много неудачных попыток")

    def test_empty_login_form_does_not_crash(self):
        for data in ({"username": "", "password": ""}, {"password": "x"}, {"username": "ivan"}):
            with self.subTest(data=data):
                response = self.client.post(self.url, data)
                self.assertEqual(response.status_code, 200)
                self.assertFalse(self.logged_in())

    def test_empty_password_does_not_reset_failure_counter(self):
        for _ in range(throttle.MAX_FAILURES - 1):
            self.login(password="wrong")
        self.login(password="")
        self.login(password="wrong")
        self.assertContains(self.login(), "Слишком много неудачных попыток")
        self.assertFalse(self.logged_in())

    def test_empty_password_is_not_counted_as_failure(self):
        for _ in range(throttle.MAX_FAILURES + 2):
            self.login(password="")
        self.assertTrue(self.login(), "правильный пароль должен пройти")
        self.assertTrue(self.logged_in())

    def test_lock_lasts_full_lock_period_after_last_failure(self):
        for _ in range(throttle.MAX_FAILURES):
            self.login(password="wrong")
        with CaptureQueriesContext(connection):
            row = connection.cursor()
            row.execute("select expires from cache_table where cache_key like %s", ["%login-failures:%"])
            expires = row.fetchone()[0]
        if timezone.is_naive(expires):
            expires = timezone.make_aware(expires, dt_timezone.utc)
        remaining = (expires - timezone.now()).total_seconds()
        self.assertGreater(remaining, throttle.LOCK_SECONDS - 60)

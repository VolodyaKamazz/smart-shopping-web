import re
from smtplib import SMTPException
from unittest import mock

from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse

from . import throttle
from .models import User

OLD = "Str0ng-pass-123"
NEW = "Brand-new-pass-456"


class PasswordResetTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("ivan", "ivan@example.com", OLD)
        self.url = reverse("accounts:password_reset")

    def request_reset(self, email="ivan@example.com"):
        return self.client.post(self.url, {"email": email})

    def reset_link(self):
        match = re.search(r"https?://[^/\s]+(/accounts/reset/\S+)", mail.outbox[-1].body)
        self.assertIsNotNone(match, mail.outbox[-1].body)
        return match.group(1)

    def test_login_page_links_to_reset(self):
        self.assertContains(self.client.get(reverse("accounts:login")), self.url)

    def test_reset_form_page_opens(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_existing_email_gets_one_letter_with_link(self):
        response = self.request_reset()
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ivan@example.com"])
        self.assertIn("/accounts/reset/", mail.outbox[0].body)

    def test_unknown_email_gets_same_answer_and_no_letter(self):
        known = self.request_reset()
        unknown = self.request_reset("nobody@example.com")
        self.assertEqual(known.status_code, unknown.status_code)
        self.assertEqual(known.url, unknown.url)
        self.assertEqual(len(mail.outbox), 1)

    def test_email_in_other_case_is_found(self):
        self.request_reset("  IVAN@Example.COM ")
        self.assertEqual(len(mail.outbox), 1)

    def test_inactive_user_gets_no_letter(self):
        User.objects.filter(pk=self.user.pk).update(is_active=False)
        self.request_reset()
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_email_is_rejected_by_form(self):
        response = self.request_reset("not-an-email")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_requests_are_limited_per_email_but_answer_stays_the_same(self):
        for _ in range(throttle.RESET_PER_EMAIL + 2):
            response = self.request_reset()
            self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), throttle.RESET_PER_EMAIL)

    def test_requests_are_limited_per_ip(self):
        for i in range(throttle.RESET_PER_IP + 3):
            User.objects.create_user(f"u{i}", f"u{i}@example.com", OLD)
            self.request_reset(f"u{i}@example.com")
        self.assertEqual(len(mail.outbox), throttle.RESET_PER_IP)

    def test_mail_failure_does_not_break_the_page(self):
        with mock.patch("django.core.mail.EmailMultiAlternatives.send", side_effect=SMTPException("down")), \
                self.assertLogs("django.contrib.auth", level="ERROR"):
            response = self.request_reset()
        self.assertRedirects(response, reverse("accounts:password_reset_done"))

    def test_full_flow_changes_password(self):
        self.request_reset()
        response = self.client.get(self.reset_link(), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Новый пароль")
        form_url = response.redirect_chain[-1][0]
        done = self.client.post(form_url, {"new_password1": NEW, "new_password2": NEW})
        self.assertRedirects(done, reverse("accounts:password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW))
        self.assertFalse(self.user.check_password(OLD))
        self.assertTrue(self.user.password.startswith("pbkdf2_sha256$"))

    def test_user_can_log_in_with_new_password(self):
        self.request_reset()
        response = self.client.get(self.reset_link(), follow=True)
        self.client.post(response.redirect_chain[-1][0], {"new_password1": NEW, "new_password2": NEW})
        fresh = Client()
        fresh.post(reverse("accounts:login"), {"username": "ivan", "password": NEW})
        self.assertIn("_auth_user_id", fresh.session)

    def test_other_sessions_are_logged_out_after_reset(self):
        other = Client()
        other.post(reverse("accounts:login"), {"username": "ivan", "password": OLD})
        self.assertEqual(other.get(reverse("accounts:cabinet")).status_code, 200)
        self.request_reset()
        response = self.client.get(self.reset_link(), follow=True)
        self.client.post(response.redirect_chain[-1][0], {"new_password1": NEW, "new_password2": NEW})
        self.assertEqual(other.get(reverse("accounts:cabinet")).status_code, 302)

    def test_simple_new_password_is_accepted(self):
        self.request_reset()
        response = self.client.get(self.reset_link(), follow=True)
        answer = self.client.post(response.redirect_chain[-1][0], {"new_password1": "12345678", "new_password2": "12345678"})
        self.assertRedirects(answer, reverse("accounts:password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("12345678"))

    def test_reset_marks_email_as_confirmed(self):
        User.objects.filter(pk=self.user.pk).update(email_confirmed=False)
        self.request_reset()
        response = self.client.get(self.reset_link(), follow=True)
        self.client.post(response.redirect_chain[-1][0], {"new_password1": NEW, "new_password2": NEW})
        self.user.refresh_from_db()
        self.assertTrue(self.user.email_confirmed)

    def test_mismatched_passwords_are_rejected(self):
        self.request_reset()
        response = self.client.get(self.reset_link(), follow=True)
        answer = self.client.post(response.redirect_chain[-1][0], {"new_password1": NEW, "new_password2": NEW + "x"})
        self.assertEqual(answer.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(OLD))

    def test_link_cannot_be_used_twice(self):
        self.request_reset()
        link = self.reset_link()
        response = self.client.get(link, follow=True)
        self.client.post(response.redirect_chain[-1][0], {"new_password1": NEW, "new_password2": NEW})
        again = Client().get(link, follow=True)
        self.assertContains(again, "Ссылка недействительна")

    def test_garbage_link_shows_invalid_page(self):
        response = self.client.get(reverse("accounts:password_reset_confirm", args=["bad", "bad-token"]))
        self.assertContains(response, "Ссылка недействительна")

    def test_token_of_another_user_does_not_work(self):
        other = User.objects.create_user("petr", "petr@example.com", OLD)
        token = default_token_generator.make_token(other)
        uid = reverse("accounts:password_reset_confirm", args=["MQ", token])  # uid 1 = ivan
        response = self.client.get(uid, follow=True)
        self.assertContains(response, "Ссылка недействительна")

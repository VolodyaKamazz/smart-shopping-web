import re
from datetime import timedelta
from smtplib import SMTPException
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from . import confirmation, throttle
from .models import User

PASSWORD = "Str0ng-pass-123"


def register_data(**overrides):
    data = {"email": "ivan@example.com", "username": "ivan", "password1": PASSWORD, "password2": PASSWORD}
    data.update(overrides)
    return data


class EmailConfirmationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.register_url = reverse("accounts:register")
        self.login_url = reverse("accounts:login")

    def register(self, **overrides):
        return self.client.post(self.register_url, register_data(**overrides))

    def link(self):
        match = re.search(r"https?://[^/\s]+(/accounts/confirm/\S+)", mail.outbox[-1].body)
        self.assertIsNotNone(match, mail.outbox[-1].body)
        return match.group(1)

    def test_registration_sends_letter_with_link(self):
        response = self.register()
        self.assertRedirects(response, reverse("accounts:confirm_sent"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ivan@example.com"])
        self.assertIn("/accounts/confirm/", mail.outbox[0].body)

    def test_sent_page_shows_address(self):
        response = self.register(follow=False) and self.client.get(reverse("accounts:confirm_sent"))
        self.assertContains(response, "ivan@example.com")

    def test_link_confirms_email_and_logs_in(self):
        self.register()
        response = self.client.get(self.link())
        self.assertRedirects(response, reverse("search:home"), fetch_redirect_response=False)
        user = User.objects.get(username="ivan")
        self.assertTrue(user.email_confirmed)
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_link_works_again_after_confirmation_without_harm(self):
        self.register()
        link = self.link()
        self.client.get(link)
        again = Client().get(link)
        self.assertEqual(again.status_code, 302)
        self.assertTrue(User.objects.get(username="ivan").email_confirmed)

    def test_unconfirmed_user_cannot_log_in_and_sees_reason(self):
        self.register()
        self.client.logout()
        response = self.client.post(self.login_url, {"username": "ivan", "password": PASSWORD})
        self.assertContains(response, "E-mail ещё не подтверждён")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_unconfirmed_login_is_not_counted_as_failed_attempt(self):
        self.register()
        for _ in range(throttle.MAX_FAILURES + 2):
            self.client.post(self.login_url, {"username": "ivan", "password": PASSWORD})
        self.client.get(self.link())
        self.client.logout()
        self.client.post(self.login_url, {"username": "ivan", "password": PASSWORD})
        self.assertIn("_auth_user_id", self.client.session)

    def test_wrong_password_does_not_reveal_unconfirmed_state(self):
        self.register()
        response = self.client.post(self.login_url, {"username": "ivan", "password": "wrong"})
        self.assertContains(response, "Неверный e-mail, имя пользователя или пароль")
        self.assertNotContains(response, "не подтверждён")

    def test_confirmed_user_logs_in_after_confirmation(self):
        self.register()
        self.client.get(self.link())
        self.client.logout()
        self.client.post(self.login_url, {"username": "ivan@example.com", "password": PASSWORD})
        self.assertIn("_auth_user_id", self.client.session)

    def test_garbage_and_tampered_links_are_invalid(self):
        self.register()
        token = self.link().rstrip("/").rsplit("/", 1)[1]
        for bad in ("garbage", token[:-3] + "abc", token + "x"):
            with self.subTest(token=bad):
                response = self.client.get(reverse("accounts:confirm_email", args=[bad]))
                self.assertContains(response, "Ссылка недействительна")
        self.assertFalse(User.objects.get(username="ivan").email_confirmed)

    def test_expired_link_is_invalid(self):
        self.register()
        link = self.link()
        later = timezone.now().timestamp() + confirmation.LIFETIME.total_seconds() + 60
        with mock.patch("django.core.signing.time.time", return_value=later):
            response = self.client.get(link)
        self.assertContains(response, "Ссылка недействительна")
        self.assertFalse(User.objects.get(username="ivan").email_confirmed)

    def test_link_stops_working_if_email_was_changed(self):
        self.register()
        link = self.link()
        user = User.objects.get(username="ivan")
        user.email = "new@example.com"
        user.save()
        self.assertContains(self.client.get(link), "Ссылка недействительна")

    def test_link_does_not_work_for_deactivated_user(self):
        self.register()
        User.objects.filter(username="ivan").update(is_active=False)
        self.assertContains(self.client.get(self.link()), "Ссылка недействительна")

    def test_mail_failure_does_not_break_registration(self):
        with mock.patch("django.core.mail.EmailMultiAlternatives.send", side_effect=SMTPException("down")), \
                self.assertLogs("accounts", level="ERROR"):
            response = self.register()
        self.assertRedirects(response, reverse("accounts:confirm_sent"))
        self.assertTrue(User.objects.filter(username="ivan").exists())

    # --- повторная отправка
    def test_resend_sends_new_letter(self):
        self.register()
        response = self.client.post(reverse("accounts:resend_confirmation"), {"email": "IVAN@example.com"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("/accounts/confirm/", mail.outbox[1].body)

    def test_resend_answer_is_same_for_unknown_and_confirmed_emails(self):
        self.register()
        self.client.get(self.link())
        self.client.get(reverse("search:home"))  # показывает и «съедает» сообщение о подтверждении
        outbox_before = len(mail.outbox)
        known = self.client.post(reverse("accounts:resend_confirmation"), {"email": "ivan@example.com"})
        unknown = self.client.post(reverse("accounts:resend_confirmation"), {"email": "nobody@example.com"})
        strip_csrf = lambda response: re.sub(rb'value="[^"]{20,}"', b"", response.content)
        self.assertEqual(strip_csrf(known), strip_csrf(unknown))
        self.assertEqual(len(mail.outbox), outbox_before)

    def test_resend_is_limited(self):
        self.register()
        for _ in range(throttle.RESET_PER_EMAIL + 3):
            self.client.post(reverse("accounts:resend_confirmation"), {"email": "ivan@example.com"})
        self.assertEqual(len(mail.outbox), throttle.RESET_PER_EMAIL)

    def test_login_page_links_to_resend(self):
        self.assertContains(self.client.get(self.login_url), reverse("accounts:resend_confirmation"))

    # --- занятые адреса и имена
    def test_unconfirmed_email_can_be_registered_again(self):
        self.register()
        self.client.logout()
        response = self.register(username="ivan2")
        self.assertRedirects(response, reverse("accounts:confirm_sent"))
        users = User.objects.all()
        self.assertEqual([u.username for u in users], ["ivan2"])
        self.assertEqual(len(mail.outbox), 2)

    def test_old_confirmation_link_does_not_work_after_re_registration(self):
        self.register()
        old = self.link()
        self.register(username="ivan2")
        self.assertContains(Client().get(old), "Ссылка недействительна")

    def test_confirmed_email_cannot_be_taken_over(self):
        self.register()
        self.client.get(self.link())
        self.client.logout()
        response = self.register(username="other")
        self.assertContains(response, "уже зарегистрирован")
        self.assertEqual(User.objects.count(), 1)

    def test_fresh_unconfirmed_username_stays_taken(self):
        self.register()
        response = self.register(username="ivan", email="second@example.com")
        self.assertContains(response, "уже занято")
        self.assertEqual(User.objects.count(), 1)

    def test_expired_unconfirmed_username_is_released(self):
        self.register()
        User.objects.update(date_joined=timezone.now() - confirmation.LIFETIME - timedelta(minutes=1))
        response = self.register(username="ivan", email="second@example.com")
        self.assertRedirects(response, reverse("accounts:confirm_sent"))
        self.assertEqual(User.objects.get().email, "second@example.com")

    def test_users_created_by_admin_or_code_are_confirmed(self):
        self.assertTrue(User.objects.create_user("code", "code@example.com", PASSWORD).email_confirmed)
        self.assertTrue(User.objects.create_superuser("root", "root@example.com", PASSWORD).email_confirmed)


class UsernameRulesTests(TestCase):
    def register(self, username):
        return self.client.post(reverse("accounts:register"), register_data(username=username))

    def test_allowed_usernames(self):
        for i, name in enumerate(("ivan", "Ivan_99", "_x_", "12345", "a" * 32)):
            with self.subTest(name=name):
                response = self.client.post(reverse("accounts:register"), register_data(
                    username=name, email=f"user{i}@example.com"))
                self.assertRedirects(response, reverse("accounts:confirm_sent"), fetch_redirect_response=False)
                self.client.logout()

    def test_rejected_usernames(self):
        for name in ("a" * 33, "iv an", "ivan-1", "ivan.1", "ivan@mail", "ivan!", "иван", "иван+1", "a/b", "😀"):
            with self.subTest(name=name):
                response = self.register(name)
                self.assertEqual(response.status_code, 200)
                self.assertFalse(User.objects.filter(email="ivan@example.com").exists())

    def test_length_limit_is_32_in_model_and_form(self):
        self.assertEqual(User._meta.get_field("username").max_length, 32)
        self.assertContains(self.client.get(reverse("accounts:register")), 'maxlength="32"')

    def test_rules_are_shown_to_user(self):
        self.assertContains(self.client.get(reverse("accounts:register")), "До 32 символов")

    def test_username_validation_error_is_readable(self):
        self.assertContains(self.register("ivan-1"), "только латиницу, цифры и символ _")

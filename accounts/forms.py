import logging

from django import forms
from django.contrib.auth.forms import (AuthenticationForm, PasswordResetForm, SetPasswordForm,
                                       UserCreationForm, UsernameField)
from django.core.exceptions import ValidationError
from django.utils import timezone

from . import confirmation, throttle
from .models import User

logger = logging.getLogger(__name__)


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "username")
        labels = {"email": "E-mail", "username": "Имя пользователя"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.pop("autofocus", None)
        self.fields["email"].widget.attrs.update(autofocus=True, autocomplete="email")
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        User.objects.filter(email__iexact=email, email_confirmed=False).delete()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Пользователь с таким e-mail уже зарегистрирован", code="unique")
        return email

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if username:
            expired = timezone.now() - confirmation.LIFETIME
            User.objects.filter(username__iexact=username, email_confirmed=False, date_joined__lt=expired).delete()
        return super().clean_username()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email_confirmed = False
        if commit:
            user.save()
            self.save_m2m()
        return user


class LoginForm(AuthenticationForm):
    username = UsernameField(
        label="E-mail или имя пользователя",
        widget=forms.TextInput(attrs={"class": "form-control", "autofocus": True, "autocomplete": "username"}))
    password = forms.CharField(
        label="Пароль", strip=False,
        widget=forms.PasswordInput(attrs={"class": "form-control", "autocomplete": "current-password"}))
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Неверный e-mail, имя пользователя или пароль",
        "unconfirmed": "E-mail ещё не подтверждён. Проверьте почту или запросите письмо повторно",
        "locked": f"Слишком много неудачных попыток входа. Попробуйте через {throttle.LOCK_SECONDS // 60} минут",
    }

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.email_confirmed:
            raise ValidationError(self.error_messages["unconfirmed"], code="unconfirmed")

    def clean(self):
        login = self.cleaned_data.get("username")
        if login and throttle.is_locked(self.request, login):
            raise ValidationError(self.error_messages["locked"], code="locked")
        try:
            cleaned = super().clean()
        except ValidationError as exc:
            if login and exc.code == "invalid_login":
                throttle.register_failure(self.request, login)
            raise
        if login and self.get_user() is not None:
            throttle.reset(self.request, login)
        return cleaned


class PasswordResetRequestForm(PasswordResetForm):
    email = forms.EmailField(
        label="E-mail", max_length=254,
        widget=forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email", "autofocus": True}))

    def save(self, **kwargs):
        if throttle.allow_reset_request(kwargs.get("request"), self.cleaned_data["email"]):
            super().save(**kwargs)

    def send_mail(self, *args, **kwargs):
        try:
            super().send_mail(*args, **kwargs)
        except Exception:
            logger.exception("Не удалось отправить письмо для восстановления пароля")


class NewPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def save(self, commit=True):
        self.user.email_confirmed = True
        return super().save(commit)


class ResendConfirmationForm(forms.Form):
    email = forms.EmailField(
        label="E-mail", max_length=254,
        widget=forms.EmailInput(attrs={"class": "form-control", "autocomplete": "email", "autofocus": True}))


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("city", "delivery_priority", "budget_max")
        widgets = {
            "city": forms.Select(attrs={"class": "form-select"}),
            "delivery_priority": forms.Select(attrs={"class": "form-select"}),
            "budget_max": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "100", "placeholder": "Например: 50000"}),
        }
        labels = {
            "city": "Город доставки",
            "delivery_priority": "Что важнее",
            "budget_max": "Максимальный бюджет, ₽",
        }

    def clean_budget_max(self):
        value = self.cleaned_data.get("budget_max")
        if value is not None and value <= 0:
            raise forms.ValidationError("Бюджет должен быть больше нуля")
        return value

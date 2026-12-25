from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

username_validator = RegexValidator(
    r"^[A-Za-z0-9_]+$", "Имя пользователя может содержать только латиницу, цифры и символ _")


class User(AbstractUser):
    username = models.CharField(
        "имя пользователя", max_length=32, unique=True, validators=[username_validator],
        help_text="До 32 символов: латиница, цифры и _",
        error_messages={"unique": "Это имя пользователя уже занято"})
    email = models.EmailField("e-mail", unique=True)
    email_confirmed = models.BooleanField("e-mail подтверждён", default=True)
    city = models.ForeignKey("delivery.City", null=True, blank=True, on_delete=models.SET_NULL, verbose_name="город")
    delivery_priority = models.CharField("приоритет", max_length=10, default="balanced",
                                         choices=[("balanced", "Баланс"), ("price", "Цена"), ("speed", "Скорость")])
    budget_max = models.DecimalField("максимальный бюджет", max_digits=12, decimal_places=2, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="reviews", verbose_name="товар")
    shop = models.ForeignKey("catalog.Shop", null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                             verbose_name="магазин")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="+", verbose_name="пользователь")
    author_name = models.CharField("автор", max_length=100, default="Покупатель")
    rating = models.PositiveSmallIntegerField("оценка", validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField("текст отзыва", max_length=2000)
    is_published = models.BooleanField("показывать", default=True)
    created_at = models.DateTimeField("дата", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["product", "is_published", "-created_at"])]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"

    def __str__(self):
        return f"{self.product_id}: {self.rating}/5 — {self.text[:40]}"

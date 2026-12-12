from django.conf import settings
from django.db import models
from django.db.models import Q


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE)
    session_token = models.CharField(max_length=32, blank=True, db_index=True)
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE)
    offer = models.ForeignKey("catalog.Offer", null=True, blank=True, on_delete=models.SET_NULL)
    price_at_add = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    target_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    last_notified_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    checked_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_changed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "product"], condition=Q(user__isnull=False),
                                    name="uniq_favorite_user_product"),
            models.UniqueConstraint(fields=["session_token", "product"], condition=Q(user__isnull=True),
                                    name="uniq_favorite_session_product"),
            models.CheckConstraint(condition=Q(user__isnull=False) | ~Q(session_token=""),
                                   name="favorite_has_owner"),
        ]


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE)
    offer = models.ForeignKey("catalog.Offer", null=True, blank=True, on_delete=models.SET_NULL)
    kind = models.CharField(max_length=20, default="price_drop")
    message = models.CharField(max_length=300)
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    emailed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "is_read"])]


class PriceChange(models.Model):
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="+", verbose_name="товар")
    favorite = models.ForeignKey(Favorite, null=True, blank=True, on_delete=models.SET_NULL, related_name="changes",
                                 verbose_name="избранное")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="+", verbose_name="пользователь")
    old_price = models.DecimalField("прежняя цена", max_digits=12, decimal_places=2)
    new_price = models.DecimalField("новая цена", max_digits=12, decimal_places=2)
    created_at = models.DateTimeField("когда обнаружено", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "изменение цены"
        verbose_name_plural = "изменения цен"

    @property
    def difference(self):
        return self.new_price - self.old_price

    def __str__(self):
        return f"{self.product_id}: {self.old_price} → {self.new_price}"

from django.contrib import admin

from . import models


@admin.register(models.Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "session_token", "price_at_add", "checked_price", "price_changed_at", "created_at")
    list_filter = ("created_at", "price_changed_at")


@admin.register(models.PriceChange)
class PriceChangeAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "old_price", "new_price", "difference", "created_at")
    list_filter = ("created_at",)
    search_fields = ("product__name",)


@admin.register(models.Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("message", "user", "kind", "is_read", "created_at")
    list_filter = ("kind", "is_read", "created_at")

from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "shop", "author_name", "rating", "is_published", "created_at")
    list_filter = ("is_published", "rating", "created_at")
    search_fields = ("text", "author_name", "product__name")
    actions = ["publish", "hide"]

    @admin.action(description="Показать выбранные отзывы")
    def publish(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Скрыть выбранные отзывы")
    def hide(self, request, queryset):
        queryset.update(is_published=False)

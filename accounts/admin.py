from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    list_display = ("username", "email", "email_confirmed", "is_staff", "is_active")
    list_filter = UserAdmin.list_filter + ("email_confirmed",)
    fieldsets = UserAdmin.fieldsets + (("Подтверждение", {"fields": ("email_confirmed",)}),)

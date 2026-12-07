from django.contrib import messages
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .owners import claim_session_favorites


@receiver(user_logged_in)
def move_session_favorites(sender, request, user, **kwargs):
    if request is None or not hasattr(request, "session"):
        return
    moved = claim_session_favorites(request, user)
    if moved:
        try:
            messages.info(request, f"Товаров из избранного перенесено в ваш аккаунт: {moved}")
        except messages.MessageFailure:
            pass

import logging
from datetime import timedelta

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse

from .models import User

logger = logging.getLogger(__name__)

SALT = "accounts.email-confirmation"
LIFETIME = timedelta(hours=24)


def make_token(user):
    return signing.dumps({"uid": user.pk, "email": user.email}, salt=SALT)


def user_from_token(token):
    try:
        data = signing.loads(token, salt=SALT, max_age=LIFETIME.total_seconds())
    except signing.BadSignature:
        return None
    return User.objects.filter(pk=data.get("uid"), email=data.get("email"), is_active=True).first()


def send_confirmation(request, user):
    url = request.build_absolute_uri(reverse("accounts:confirm_email", args=[make_token(user)]))
    context = {"user": user, "url": url, "hours": int(LIFETIME.total_seconds() // 3600)}
    try:
        send_mail(render_to_string("accounts/email/confirm_subject.txt", context).strip(),
                  render_to_string("accounts/email/confirm_email.txt", context),
                  settings.DEFAULT_FROM_EMAIL, [user.email])
        return True
    except Exception:
        logger.exception("Не удалось отправить письмо для подтверждения e-mail")
        return False

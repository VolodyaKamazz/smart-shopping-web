from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from favorites.models import Favorite
from search.models import SearchRequest

from . import confirmation, throttle
from .forms import ProfileForm, RegisterForm, ResendConfirmationForm
from .models import User

BACKEND = "accounts.backends.EmailOrUsernameBackend"


def register(request):
    if request.user.is_authenticated:
        return redirect("search:home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        if throttle.allow_confirm_request(request, user.email):
            confirmation.send_confirmation(request, user)
        request.session["confirm_email"] = user.email
        return redirect("accounts:confirm_sent")
    return render(request, "accounts/register.html", {"form": form})


def confirm_sent(request):
    return render(request, "accounts/confirm_sent.html", {"email": request.session.get("confirm_email")})


def confirm_email(request, token):
    user = confirmation.user_from_token(token)
    if user is None:
        return render(request, "accounts/confirm_invalid.html")
    if not user.email_confirmed:
        user.email_confirmed = True
        user.save(update_fields=["email_confirmed"])
    login(request, user, backend=BACKEND)
    messages.success(request, "E-mail подтверждён, добро пожаловать!")
    return redirect("search:home")


def resend_confirmation(request):
    form = ResendConfirmationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].strip().lower()
        user = User.objects.filter(email__iexact=email, email_confirmed=False, is_active=True).first()
        if user and throttle.allow_confirm_request(request, email):
            confirmation.send_confirmation(request, user)
        request.session.pop("confirm_email", None)
        return render(request, "accounts/confirm_sent.html", {"email": None})
    return render(request, "accounts/resend_confirmation.html", {"form": form})


@login_required
def cabinet(request):
    """Личный кабинет: история запросов и избранное."""
    return render(request, "accounts/cabinet.html", {
        "history": SearchRequest.objects.filter(user=request.user).order_by("-created_at")[:20],
        "favorites": Favorite.objects.filter(user=request.user).select_related("product"),
    })


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Профиль сохранён")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form})

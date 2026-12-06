import hashlib
import time

from django.core.cache import cache

MAX_FAILURES = 5
LOCK_SECONDS = 15 * 60


def _normalize(login):
    return (login or "").strip().lower()


def _key(request, login):
    ip = request.META.get("REMOTE_ADDR", "") if request is not None else ""
    digest = hashlib.sha256(f"{ip}|{_normalize(login)}".encode()).hexdigest()[:32]
    return f"login-failures:{digest}"


def is_locked(request, login):
    if not _normalize(login):
        return False
    return cache.get(_key(request, login), 0) >= MAX_FAILURES


def register_failure(request, login):
    if not _normalize(login):
        return
    key = _key(request, login)
    cache.set(key, cache.get(key, 0) + 1, LOCK_SECONDS)


def reset(request, login):
    if not _normalize(login):
        return
    cache.delete(_key(request, login))


RESET_WINDOW = 60 * 60
RESET_PER_EMAIL = 3
RESET_PER_IP = 10


def _hit(key, limit, window):
    now = time.time()
    count, start = cache.get(key) or (0, now)
    if now - start >= window:
        count, start = 0, now
    if count >= limit:
        return False
    cache.set(key, (count + 1, start), max(1, int(window - (now - start))))
    return True


def _digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:32]


def allow_mail_request(request, email, kind):
    ip = request.META.get("REMOTE_ADDR", "") if request is not None else ""
    email_ok = _hit(f"{kind}-email:{_digest(_normalize(email))}", RESET_PER_EMAIL, RESET_WINDOW)
    ip_ok = _hit(f"{kind}-ip:{_digest(ip)}", RESET_PER_IP, RESET_WINDOW)
    return email_ok and ip_ok


def allow_reset_request(request, email):
    return allow_mail_request(request, email, "reset")


def allow_confirm_request(request, email):
    return allow_mail_request(request, email, "confirm")

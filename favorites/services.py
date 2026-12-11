import logging

from django.db import transaction
from django.utils import timezone

from .models import Favorite, Notification, PriceChange
from .owners import current_price

logger = logging.getLogger(__name__)


def _money(value):
    return f"{value:,.0f}".replace(",", "\u00a0")


def _notification_text(favorite, old, new):
    name = favorite.product.name
    if new < old:
        return f"Цена снизилась: {name} — было {_money(old)} ₽, стало {_money(new)} ₽"
    return f"Цена изменилась: {name} — было {_money(old)} ₽, стало {_money(new)} ₽"


def _check_one(favorite, now):
    current = current_price(favorite)
    if current is None:
        return None
    reference = favorite.checked_price if favorite.checked_price is not None else favorite.price_at_add
    fields = ["checked_price"]
    favorite.checked_price = current
    change = None
    if reference is not None and current != reference:
        change = PriceChange.objects.create(product=favorite.product, favorite=favorite, user=favorite.user,
                                            old_price=reference, new_price=current)
        if favorite.user_id:
            Notification.objects.create(user=favorite.user, product=favorite.product, offer=favorite.offer,
                                        kind="price_drop" if current < reference else "price_change",
                                        message=_notification_text(favorite, reference, current), price=current)
            favorite.last_notified_price = current
            fields.append("last_notified_price")
    if favorite.price_at_add is not None:
        marked = favorite.price_changed_at
        if current != favorite.price_at_add:
            favorite.price_changed_at = now if change is not None or marked is None else marked
        else:
            favorite.price_changed_at = None
        if favorite.price_changed_at != marked:
            fields.append("price_changed_at")
    favorite.save(update_fields=fields)
    return change


def check_price_changes(product_ids=None) -> int:
    """Сверяет текущие цены с последней проверкой: при изменении ставит метку, пишет запись в админку и уведомление."""
    favorites = Favorite.objects.select_related("product", "offer", "user")
    if product_ids is not None:
        favorites = favorites.filter(product_id__in=list(product_ids))
    now = timezone.now()
    changed = 0
    for favorite in favorites:
        try:
            with transaction.atomic():
                if _check_one(favorite, now) is not None:
                    changed += 1
        except Exception:
            logger.exception("Не удалось проверить цену избранного %s", favorite.pk)
    return changed


def check_shop_favorites(shop) -> int:
    product_ids = (Favorite.objects.filter(product__offers__shop=shop).values_list("product_id", flat=True).distinct())
    return check_price_changes(list(product_ids))

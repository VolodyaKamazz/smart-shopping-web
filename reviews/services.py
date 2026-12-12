from django.db.models import Avg, Count

from .models import Review

DEFAULT_LIMIT = 5
MAX_LIMIT = 20


def _int(value, default, low, high):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, number))


def reviews_for_offer(offer, limit=None, offset=None):
    limit = _int(limit, DEFAULT_LIMIT, 1, MAX_LIMIT)
    offset = _int(offset, 0, 0, 100000)
    if offer.product_id is None:
        return {"count": 0, "average": None, "more": False, "reviews": []}
    published = Review.objects.filter(product_id=offer.product_id, is_published=True)
    stats = published.aggregate(count=Count("id"), average=Avg("rating"))
    page = list(published.select_related("shop")[offset:offset + limit])
    average = stats["average"]
    return {
        "count": stats["count"],
        "average": None if average is None else round(float(average), 1),
        "more": offset + len(page) < stats["count"],
        "reviews": [
            {"id": r.id, "author": r.author_name, "rating": r.rating, "text": r.text,
             "shop": r.shop.name if r.shop else "", "created_at": r.created_at.strftime("%d.%m.%Y")}
            for r in page
        ],
    }

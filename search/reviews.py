"""Отзывы для страницы предложения: данные из reviews.Review, вкладки, сортировка.

Модель отзыва пока без лайков, дизлайков и фото: эти поля пустые, вёрстка скрывает их, когда данных нет.
Когда бэкенд их добавит, достаточно отдать их из source().
"""
from datetime import date

from reviews.models import Review

TABS = (("all", "Все отзывы"), ("photo", "С фото"), ("low", "С низкой оценкой"))
SORTS = (("new", "Сначала новые"), ("useful", "Сначала полезные"),
         ("high", "Сначала с высокой оценкой"), ("low", "Сначала с низкой оценкой"))
LOW_RATING = 3
PAGE_SIZE = 20

def source(offer):
    """Опубликованные отзывы на товар предложения."""
    if offer.product_id is None:
        return []
    rows = Review.objects.filter(product_id=offer.product_id, is_published=True).select_related("shop")
    return [{"id": r.id, "author": r.author_name, "date": r.created_at.date(), "rating": r.rating, "text": r.text,
             "shop": r.shop.name if r.shop else "", "likes": 0, "dislikes": 0, "photos": []} for r in rows]


def _get(review, name, default=None):
    return review.get(name, default) if isinstance(review, dict) else getattr(review, name, default)


def initials(author):
    parts = [p for p in str(author or "").replace(".", " ").split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def normalize(review):
    rating = int(_get(review, "rating") or 0)
    return {
        "id": _get(review, "id"),
        "author": _get(review, "author") or "Покупатель",
        "initials": initials(_get(review, "author")),
        "date": _get(review, "date"),
        "rating": rating,
        "stars": [i <= rating for i in range(1, 6)],
        "text": _get(review, "text") or "",
        "likes": int(_get(review, "likes") or 0),
        "dislikes": int(_get(review, "dislikes") or 0),
        "photos": list(_get(review, "photos") or []),
        "shop": _get(review, "shop") or "",
    }


TAB_FILTERS = {
    "all": lambda r: True,
    "photo": lambda r: bool(r["photos"]),
    "low": lambda r: 0 < r["rating"] <= LOW_RATING,
}

SORT_KEYS = {
    "useful": lambda r: (-(r["likes"] - r["dislikes"]), -(r["date"] or date.min).toordinal()),
    "new": lambda r: -(r["date"] or date.min).toordinal(),
    "high": lambda r: (-r["rating"], -(r["date"] or date.min).toordinal()),
    "low": lambda r: (r["rating"], -(r["date"] or date.min).toordinal()),
}


def reviews_word(n):
    if n % 10 == 1 and n % 100 != 11:
        return "отзыв"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return "отзыва"
    return "отзывов"


def choose(value, options, default):
    keys = [key for key, _ in options]
    return value if value in keys else default


def build(raw_reviews, tab, sort):
    reviews = [normalize(r) for r in raw_reviews]
    rated = [r["rating"] for r in reviews if r["rating"]]
    counts = {key: sum(1 for r in reviews if TAB_FILTERS[key](r)) for key, _ in TABS}
    shown = sorted((r for r in reviews if TAB_FILTERS[tab](r)), key=SORT_KEYS[sort])
    return {
        "average": round(sum(rated) / len(rated), 1) if rated else None,
        "total": len(reviews),
        "tabs": [{"key": key, "label": label, "count": counts[key]} for key, label in TABS],
        "reviews": shown,
    }

import logging
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from delivery import services as delivery_services
from recommender import services as recommender

from .deadline import DELIVERY_BUDGET, Deadline
from .degraded import DEADLINE_HIT, DELIVERY_FAILED, EXPLANATION_FAILED, PROFILE_FAILED, RANKING_FAILED
from .models import SearchResult

logger = logging.getLogger(__name__)

PRIORITIES = recommender.PRIORITIES
CRITERIA = [("balanced", "Баланс"), ("price", "Цена"), ("speed", "Скорость")]
MAX_RESULTS = 50
DELIVERY_FIELDS = ("delivery_price", "delivery_min_days", "delivery_max_days", "delivery_source", "delivery_method")


def delivery_map(offers, city, priority="balanced", deadline=None, degraded=None):
    degraded = set() if degraded is None else degraded
    if city is None:
        return {offer.id: None for offer in offers}
    stage = Deadline(DELIVERY_BUDGET) if deadline is None else deadline.share(DELIVERY_BUDGET)
    try:
        context = delivery_services.DeliveryContext(offers, city)
    except Exception:
        logger.exception("Не удалось загрузить правила доставки")
        degraded.add(DELIVERY_FAILED)
        return {offer.id: None for offer in offers}
    infos = {}
    for offer in offers:
        if stage.expired:
            degraded.add(DEADLINE_HIT)
            infos[offer.id] = None
            continue
        try:
            infos[offer.id] = delivery_services.calc_delivery(offer, city, priority, context)
        except Exception:
            logger.exception("Не удалось рассчитать доставку для предложения %s", offer.id)
            degraded.add(DELIVERY_FAILED)
            infos[offer.id] = None
    return infos


def delivery_fields(info):
    if info is None:
        return dict(zip(DELIVERY_FIELDS, (None, None, None, "", "")))
    return dict(zip(DELIVERY_FIELDS, (info.price, info.min_days, info.max_days, info.source, info.method)))


def offer_input(offer, info):
    return {
        "id": offer.id,
        "shop": offer.shop.name,
        "title": offer.title_raw,
        "price": offer.price,
        "delivery_price": info.price if info else None,
        "min_days": info.min_days if info else None,
        "max_days": info.max_days if info else None,
        "rating": offer.shop.rating,
        "rating_count": offer.shop.rating_count,
    }


PRIORITY_LABELS = dict(CRITERIA)


def simple_rank(offers, budget=None):
    items = []
    for offer in offers:
        total = Decimal(str(offer["price"])) + Decimal(str(offer.get("delivery_price") or 0))
        if budget is not None and total > Decimal(str(budget)):
            continue
        items.append({**offer, "total_price": total, "score": 0.0, "priority": "balanced", "breakdown": {}})
    items.sort(key=lambda item: (item["total_price"], item["id"]))
    for position, item in enumerate(items, start=1):
        item["rank"] = position
        item["is_recommended"] = position == 1
    return items


def _rank(inputs, profile, degraded):
    try:
        return recommender.rank(inputs, profile)
    except Exception:
        logger.exception("Не удалось рассчитать оценку предложений")
        degraded.add(RANKING_FAILED)
        return simple_rank(inputs, profile.get("budget_max"))


def _money(value):
    return f"{value:,.0f}".replace(",", "\u00a0")


def profile_note(facts):
    if not isinstance(facts, dict):
        return None
    profile = facts.get("profile") or {}
    if not profile.get("applied"):
        return None
    budget = profile.get("budget_max")
    priority = profile.get("priority")
    chosen = facts.get("priority_source") == "chosen"
    if budget is None and (priority in (None, "balanced") or chosen):
        return None
    parts = []
    if priority in PRIORITY_LABELS and (priority != "balanced" or budget is not None):
        parts.append(f"приоритет «{PRIORITY_LABELS[priority]}»" + (" (выбран вручную)" if chosen else ""))
    if budget is not None:
        text = f"бюджет до {_money(budget)} ₽"
        excluded = facts.get("excluded_over_budget") or 0
        if excluded:
            text += f", скрыто предложений дороже бюджета: {excluded}"
        parts.append(text)
    return "Учтён ваш профиль: " + ", ".join(parts) if parts else None


def profile_for(search):
    user = search.user
    priority = user.delivery_priority if user else "balanced"
    return {"priority": priority if priority in PRIORITIES else "balanced",
            "budget_max": user.budget_max if user else None}


def stale_shop_names(offers):
    now = timezone.now()
    shops = {offer.shop_id: offer.shop for offer in offers}
    return sorted(shop.name for shop in shops.values() if shop.has_stale_data(now))


def apply_recommendation(search, ranked, offers_by_id, priority, base_facts=None, degraded=None):
    degraded = set() if degraded is None else degraded
    facts = dict(base_facts or {})
    facts["criterion"] = priority
    search.recommended_offer = None
    search.explanation = ""
    if ranked:
        search.recommended_offer = offers_by_id[ranked[0]["id"]]
        try:
            search.explanation, explained = recommender.build_explanation(ranked[0], ranked[1:])
            facts.update(explained)
        except Exception:
            logger.exception("Не удалось построить объяснение для запроса %s", search.pk)
            degraded.add(EXPLANATION_FAILED)
    facts["degraded_reasons"] = sorted(degraded)
    search.facts = facts
    search.degraded = bool(degraded)
    search.save(update_fields=["recommended_offer", "explanation", "facts", "degraded"])


def rank_and_save(search, offers, deadline=None, priority=None, carry_excluded=0, priority_source=None):
    degraded = set()
    try:
        profile = profile_for(search)
    except Exception:
        logger.exception("Не удалось загрузить профиль пользователя для запроса %s", search.pk)
        degraded.add(PROFILE_FAILED)
        profile = {"priority": "balanced", "budget_max": None}
    if priority in PRIORITIES:
        profile["priority"] = priority
    source = priority_source or ("chosen" if priority in PRIORITIES else "profile" if search.user_id else "default")
    infos = delivery_map(offers, search.city, profile["priority"], deadline, degraded)
    offers_by_id = {offer.id: offer for offer in offers}
    ranked = _rank([offer_input(o, infos[o.id]) for o in offers], profile, degraded)[:MAX_RESULTS]

    rows = [
        SearchResult(
            search=search, offer=offers_by_id[item["id"]], rank=item["rank"], score=item["score"],
            breakdown=item["breakdown"], item_price=item["price"], total_price=item["total_price"],
            is_recommended=item["is_recommended"], **delivery_fields(infos[item["id"]]))
        for item in ranked
    ]
    with transaction.atomic():
        search.results.all().delete()
        SearchResult.objects.bulk_create(rows)

    budget = profile["budget_max"]
    base_facts = {
        "budget_max": None if budget is None else float(budget),
        "excluded_over_budget": carry_excluded + len(offers) - len(ranked) if budget is not None else 0,
        "stale_shops": stale_shop_names([offers_by_id[item["id"]] for item in ranked]),
        "priority_source": source,
        "profile": {"applied": search.user_id is not None and PROFILE_FAILED not in degraded,
                    "priority": profile["priority"], "budget_max": None if budget is None else float(budget)},
    }
    apply_recommendation(search, ranked, offers_by_id, profile["priority"], base_facts, degraded)
    return len(ranked)


def recalculate(search, priority):
    results = list(search.results.select_related("offer__shop"))
    degraded = set()
    infos = delivery_map([r.offer for r in results], search.city, priority, degraded=degraded)
    inputs = [offer_input(r.offer, infos[r.offer_id]) | {"price": r.item_price} for r in results]
    ranked = _rank(inputs, {"priority": priority}, degraded)
    by_result = {r.offer_id: r for r in results}
    for item in ranked:
        result = by_result[item["id"]]
        result.rank, result.score = item["rank"], item["score"]
        result.breakdown, result.is_recommended = item["breakdown"], item["is_recommended"]
        result.total_price = item["total_price"]
        for name, value in delivery_fields(infos[item["id"]]).items():
            setattr(result, name, value)
    SearchResult.objects.bulk_update(
        results, ["rank", "score", "breakdown", "is_recommended", "total_price", *DELIVERY_FIELDS])
    kept = ("budget_max", "excluded_over_budget", "stale_shops")
    base_facts = {key: search.facts[key] for key in kept if key in search.facts}
    base_facts["priority_source"] = "chosen"
    if isinstance(search.facts.get("profile"), dict):
        base_facts["profile"] = {**search.facts["profile"], "priority": priority}
    apply_recommendation(search, ranked, {r.offer_id: r.offer for r in results}, priority, base_facts, degraded)


def change_city(search, city):
    offers = [r.offer for r in search.results.select_related("offer__shop", "offer__product")]
    facts = search.facts if isinstance(search.facts, dict) else {}
    search.city = city
    search.save(update_fields=["city"])
    rank_and_save(search, offers, priority=facts.get("criterion"), carry_excluded=facts.get("excluded_over_budget") or 0,
                  priority_source=facts.get("priority_source"))

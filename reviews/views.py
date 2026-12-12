from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from catalog.models import Offer

from .services import reviews_for_offer


@require_GET
def offer_reviews(request, offer_id):
    offer = get_object_or_404(Offer, pk=offer_id)
    data = reviews_for_offer(offer, request.GET.get("limit"), request.GET.get("offset"))
    data["offer_id"] = offer.id
    data["product_id"] = offer.product_id
    return JsonResponse(data, json_dumps_params={"ensure_ascii": False})

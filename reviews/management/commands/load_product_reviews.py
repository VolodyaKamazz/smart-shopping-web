import json
from datetime import datetime

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from catalog.models import Product, Shop
from reviews.models import Review

REVIEWS_FILE = settings.BASE_DIR / "demo_data" / "reviews.json"


class Command(BaseCommand):
    help = "Загружает отзывы к товарам из demo_data/reviews.json. Товары, у которых уже есть отзывы, пропускаются"

    def handle(self, *args, **options):
        items = json.loads(REVIEWS_FILE.read_text(encoding="utf-8"))
        products = {p.match_key: p for p in Product.objects.exclude(match_key="")}
        shops = {s.name: s for s in Shop.objects.all()}
        has_reviews = set(Review.objects.values_list("product_id", flat=True))
        created = skipped = 0
        for item in items:
            product = products.get(item["match_key"])
            if product is None or product.pk in has_reviews:
                skipped += 1
                continue
            review = Review.objects.create(product=product, shop=shops.get(item["shop"]), author_name=item["author"],
                                           rating=item["rating"], text=item["text"])
            moment = timezone.make_aware(datetime.strptime(item["date"], "%Y-%m-%d %H:%M:%S"))
            Review.objects.filter(pk=review.pk).update(created_at=moment)
            created += 1
        self.stdout.write(f"Создано отзывов: {created}, пропущено: {skipped}")

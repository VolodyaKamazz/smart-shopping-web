from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Offer, Product, Shop

from .models import Review


class ReviewsBase(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Смартфоны", slug="phones")
        self.product = Product.objects.create(category=category, name="Телефон 1")
        self.empty_product = Product.objects.create(category=category, name="Телефон 2")
        self.shop = Shop.objects.create(name="DNS")
        self.offer = self.make_offer(self.product, "a1")
        self.empty_offer = self.make_offer(self.empty_product, "a2")
        self.orphan = Offer.objects.create(shop=self.shop, external_id="x", url="https://shop.example/x",
                                           title_raw="Без товара", price=Decimal("10"))

    def make_offer(self, product, external_id):
        return Offer.objects.create(product=product, shop=self.shop, external_id=external_id,
                                    url="https://shop.example/item", title_raw=product.name, price=Decimal("1000"))

    def review(self, rating=5, text="Хорошо", **extra):
        return Review.objects.create(product=self.product, shop=self.shop, rating=rating, text=text, **extra)

    def get(self, offer, **params):
        return self.client.get(reverse("reviews:offer", args=[offer.id]), params)


class ReviewListTests(ReviewsBase):
    def test_returns_reviews_with_summary(self):
        self.review(5, "Отлично")
        self.review(3, "Нормально")
        data = self.get(self.offer).json()
        self.assertEqual(data["count"], 2)
        self.assertEqual(data["average"], 4.0)
        self.assertEqual({r["text"] for r in data["reviews"]}, {"Отлично", "Нормально"})
        self.assertEqual(data["offer_id"], self.offer.id)

    def test_review_fields(self):
        self.review(4, "Ок", author_name="Анна")
        item = self.get(self.offer).json()["reviews"][0]
        self.assertEqual(item["author"], "Анна")
        self.assertEqual(item["rating"], 4)
        self.assertEqual(item["shop"], "DNS")
        self.assertRegex(item["created_at"], r"^\d{2}\.\d{2}\.\d{4}$")

    def test_newest_first(self):
        first = self.review(text="старый")
        second = self.review(text="новый")
        Review.objects.filter(pk=first.pk).update(created_at="2026-01-01T10:00:00Z")
        texts = [r["text"] for r in self.get(self.offer).json()["reviews"]]
        self.assertEqual(texts, [second.text, first.text])

    def test_hidden_reviews_are_not_shown(self):
        self.review(text="виден")
        self.review(text="скрыт", is_published=False)
        data = self.get(self.offer).json()
        self.assertEqual([r["text"] for r in data["reviews"]], ["виден"])
        self.assertEqual(data["count"], 1)

    def test_empty_list(self):
        data = self.get(self.empty_offer).json()
        self.assertEqual(data, {"count": 0, "average": None, "more": False, "reviews": [],
                                "offer_id": self.empty_offer.id, "product_id": self.empty_product.id})

    def test_offer_without_product(self):
        data = self.get(self.orphan).json()
        self.assertEqual(data["count"], 0)
        self.assertIsNone(data["product_id"])

    def test_unknown_offer_is_404(self):
        self.assertEqual(self.client.get(reverse("reviews:offer", args=[99999])).status_code, 404)

    def test_post_not_allowed(self):
        self.assertEqual(self.client.post(reverse("reviews:offer", args=[self.offer.id])).status_code, 405)

    def test_other_product_reviews_are_not_mixed(self):
        Review.objects.create(product=self.empty_product, rating=1, text="чужой")
        self.review(text="свой")
        self.assertEqual([r["text"] for r in self.get(self.offer).json()["reviews"]], ["свой"])

    def test_reviews_are_shared_between_offers_of_one_product(self):
        other = self.make_offer(self.product, "a3")
        self.review(text="общий")
        self.assertEqual(self.get(other).json()["count"], 1)


class ReviewPagingTests(ReviewsBase):
    def setUp(self):
        super().setUp()
        for number in range(12):
            self.review(text=f"отзыв {number}")

    def test_default_page_size(self):
        data = self.get(self.offer).json()
        self.assertEqual(len(data["reviews"]), 5)
        self.assertTrue(data["more"])
        self.assertEqual(data["count"], 12)

    def test_offset_and_last_page(self):
        data = self.get(self.offer, offset="10").json()
        self.assertEqual(len(data["reviews"]), 2)
        self.assertFalse(data["more"])

    def test_limit_is_capped(self):
        self.assertEqual(len(self.get(self.offer, limit="500").json()["reviews"]), 12)

    def test_garbage_params_use_defaults(self):
        data = self.get(self.offer, limit="abc", offset="-3").json()
        self.assertEqual(len(data["reviews"]), 5)

    def test_pages_do_not_overlap(self):
        first = [r["id"] for r in self.get(self.offer, limit="5").json()["reviews"]]
        second = [r["id"] for r in self.get(self.offer, limit="5", offset="5").json()["reviews"]]
        self.assertFalse(set(first) & set(second))


class DemoReviewsCommandTests(ReviewsBase):
    def test_creates_reviews_once(self):
        call_command("load_demo_reviews", stdout=StringIO())
        created = Review.objects.count()
        self.assertGreater(created, 0)
        call_command("load_demo_reviews", stdout=StringIO())
        self.assertEqual(Review.objects.count(), created)

    def test_products_without_offers_are_skipped(self):
        lonely = Product.objects.create(category=self.product.category, name="Без предложений")
        call_command("load_demo_reviews", stdout=StringIO())
        self.assertFalse(Review.objects.filter(product=lonely).exists())

from decimal import Decimal

from django.urls import reverse

from favorites.test_favorites import FavBase
from reviews.models import Review
from search import reviews
from search.test_ranking import RankingBase


class PriceBadgeTests(FavBase):
    def page(self):
        return self.client.get(self.list_url).content.decode()

    def test_price_dropped(self):
        self.add(offer_id=self.o_dns.id)
        self.o_dns.price = Decimal("25000")
        self.o_dns.save()
        html = self.page()
        self.assertIn("Цена снизилась", html)
        self.assertIn("<s class=\"price-old\"", html)

    def test_price_grew(self):
        self.add(offer_id=self.o_dns.id)
        self.o_dns.price = Decimal("35000")
        self.o_dns.save()
        self.assertIn("Цена выросла", self.page())

    def test_price_same(self):
        self.add(offer_id=self.o_dns.id)
        html = self.page()
        self.assertIn("Цена без изменений", html)
        self.assertNotIn('<s class="price-old"', html)


class ReviewsPageTests(FavBase):
    def url(self, **params):
        base = reverse("search:offer_reviews", args=[self.o_dns.id])
        return base + ("?" + "&".join(f"{k}={v}" for k, v in params.items()) if params else "")

    def make(self, author, rating, text="Текст"):
        return Review.objects.create(product=self.product, shop=self.dns, author_name=author, rating=rating, text=text)

    def test_empty_state(self):
        self.assertContains(self.client.get(self.url()), "У этого товара пока нет отзывов")

    def test_unknown_offer_is_404_with_custom_page(self):
        response = self.client.get(reverse("search:offer_reviews", args=[99999]))
        self.assertContains(response, "Страница не найдена", status_code=404)

    def test_reviews_tabs_and_sort(self):
        self.make("Иван В.", 5)
        self.make("Олег Т.", 2)
        Review.objects.create(product=self.product, author_name="Скрытый", rating=1, text="x", is_published=False)
        response = self.client.get(self.url())
        self.assertContains(response, "Иван В.")
        self.assertNotContains(response, "Скрытый")
        self.assertContains(response, "Все отзывы (2)")
        self.assertContains(response, "С низкой оценкой (1)")
        low = self.client.get(self.url(tab="low"))
        self.assertContains(low, "Олег Т.")
        self.assertNotContains(low, "Иван В.")
        self.assertContains(self.client.get(self.url(tab="photo")), "Отзывов с фото пока нет")

    def test_json_api_of_backend_still_works(self):
        self.make("Иван В.", 5)
        data = self.client.get(reverse("reviews:offer", args=[self.o_dns.id])).json()
        self.assertEqual(data["count"], 1)

    def test_helpers(self):
        self.assertEqual(reviews.initials("Иван В."), "ИВ")
        self.assertEqual([reviews.reviews_word(n) for n in (1, 2, 5, 11, 21)],
                         ["отзыв", "отзыва", "отзывов", "отзывов", "отзыв"])
        self.assertEqual(reviews.choose("bogus", reviews.SORTS, "new"), "new")


class ProfileInfluenceTests(RankingBase):
    def influence(self, user=None, **params):
        search = self.run_for(user=user)
        self.client.force_login(self.user)
        url = reverse("search:results_api", args=[search.id])
        return self.client.get(url, params).json()["recommendation"]["profile"]

    def test_priority_from_profile_and_budget(self):
        self.set_priority("price", Decimal("29000"))
        profile = self.influence()
        self.assertTrue(profile["priority_from_profile"])
        self.assertEqual(profile["priority_label"], "Цена")
        self.assertEqual(profile["city"], "Екатеринбург")
        self.assertEqual(profile["budget_max"], 29000.0)
        self.assertGreaterEqual(profile["excluded"], 1)
        self.assertEqual(sum(f["weight"] for f in profile["factors"]), 100)

    def test_manual_criterion_is_not_from_profile(self):
        self.set_priority("price")
        search = self.run_for()
        self.client.force_login(self.user)
        data = self.client.get(reverse("search:results_api", args=[search.id]), {"criterion": "speed"}).json()
        profile = data["recommendation"]["profile"]
        self.assertFalse(profile["priority_from_profile"])
        self.assertEqual(profile["profile_priority_label"], "Цена")

    def test_results_items_have_reviews_link(self):
        search = self.run_for()
        self.client.force_login(self.user)
        item = self.client.get(reverse("search:results_api", args=[search.id])).json()["items"][0]
        self.assertEqual(item["reviews_url"], reverse("search:offer_reviews", args=[item["offer_id"]]))


class ErrorPagesTests(FavBase):
    def test_404_is_detailed(self):
        response = self.client.get("/nope/")
        self.assertContains(response, "Код: HTTP 404", status_code=404)

    def test_wait_page_has_retry_form(self):
        from search.models import SearchRequest
        self.client.get("/")
        search = SearchRequest.objects.create(session_key=self.client.session.session_key or self._key(), raw_query="телефон")
        response = self.client.get(reverse("search:wait", args=[search.id]))
        self.assertContains(response, "SEARCH_TIMEOUT")
        self.assertContains(response, 'value="телефон"')

    def _key(self):
        session = self.client.session
        session.save()
        return session.session_key

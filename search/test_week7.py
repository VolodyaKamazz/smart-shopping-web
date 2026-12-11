from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse

from catalog.models import Shop

from . import degraded, ranking
from .models import SearchRequest
from .test_filters import FilterBase
from .test_ranking import RankingBase


class RatingFilterTests(FilterBase):
    def test_rating_min_keeps_only_good_shops(self):
        self.assertEqual(self.ids(rating_min="4.5"), {self.o_fast.id})

    def test_rating_min_is_inclusive(self):
        self.assertEqual(self.ids(rating_min="4.2"), {self.o_fast.id, self.o_cheap.id})

    def test_shop_without_rating_is_excluded(self):
        self.assertNotIn(self.o_plain.id, self.ids(rating_min="1"))

    def test_comma_decimal(self):
        self.assertEqual(self.ids(rating_min="4,5"), {self.o_fast.id})

    def test_garbage_is_ignored(self):
        for value in ("abc", "-1", "6", "nan", "inf", ""):
            with self.subTest(value=value):
                self.assertEqual(len(self.ids(rating_min=value)), 3)

    def test_combines_with_delivery_days(self):
        self.assertEqual(self.ids(rating_min="4", delivery_max_days="1"), {self.o_fast.id})

    def test_combines_with_price(self):
        self.assertEqual(self.ids(rating_min="4", price_max="28000"), {self.o_cheap.id})

    def test_count_follows_filter(self):
        data = self.client.get(self.url, {"rating_min": "4.5"}).json()
        self.assertEqual(data["count"], 1)


class ProfileInfluenceTests(RankingBase):
    def note(self, search):
        return ranking.profile_note(search.facts)

    def test_facts_describe_profile_for_user(self):
        self.set_priority("price", Decimal("29000"))
        search = self.run_for()
        profile = search.facts["profile"]
        self.assertTrue(profile["applied"])
        self.assertEqual(profile["priority"], "price")
        self.assertEqual(profile["budget_max"], 29000.0)
        self.assertEqual(search.facts["priority_source"], "profile")

    def test_note_mentions_priority_and_budget(self):
        self.set_priority("speed", Decimal("29000"))
        note = self.note(self.run_for())
        self.assertIn("приоритет «Скорость»", note)
        self.assertIn("бюджет до 29\u00a0000 ₽", note)

    def test_note_mentions_hidden_offers(self):
        self.set_priority("balanced", Decimal("27500"))
        self.assertIn("скрыто предложений дороже бюджета: 2", self.note(self.run_for()))

    def test_no_note_for_default_profile(self):
        self.assertIsNone(self.note(self.run_for()))

    def test_no_note_for_guest(self):
        search = SearchRequest.objects.create(raw_query="смартфон samsung", city=self.city)
        with patch("catalog.services.search_products", return_value=[self.product]), \
                patch("catalog.services.get_offers", return_value=list(self.offers)):
            from .tasks import run_search
            run_search(str(search.id))
        search.refresh_from_db()
        self.assertFalse(search.facts["profile"]["applied"])
        self.assertEqual(search.facts["priority_source"], "default")
        self.assertIsNone(self.note(search))

    def test_manual_criterion_is_marked_as_chosen(self):
        self.set_priority("price", Decimal("29000"))
        search = self.run_for()
        self.client.force_login(self.user)
        self.client.get(reverse("search:results_api", args=[search.id]), {"criterion": "speed"})
        search.refresh_from_db()
        self.assertEqual(search.facts["priority_source"], "chosen")
        self.assertEqual(search.facts["profile"]["priority"], "speed")
        self.assertIn("выбран вручную", self.note(search))

    def test_api_returns_note(self):
        self.set_priority("price", Decimal("29000"))
        search = self.run_for()
        self.client.force_login(self.user)
        data = self.client.get(reverse("search:results_api", args=[search.id])).json()
        self.assertIn("Учтён ваш профиль", data["recommendation"]["profile_note"])

    def test_city_change_keeps_profile_source(self):
        self.set_priority("price", Decimal("29000"))
        search = self.run_for()
        ranking.change_city(search, self.city)
        search.refresh_from_db()
        self.assertEqual(search.facts["priority_source"], "profile")

    def test_profile_failure_degrades_but_keeps_results(self):
        with patch("search.ranking.profile_for", side_effect=RuntimeError("boom")):
            search = self.run_for()
        self.assertEqual(search.status, "done")
        self.assertIn(degraded.PROFILE_FAILED, search.facts["degraded_reasons"])
        self.assertEqual(search.results.count(), 3)
        self.assertFalse(search.facts["profile"]["applied"])


class SimpleRankingTests(RankingBase):
    def test_ranking_failure_falls_back_to_price_order(self):
        with patch("recommender.services.rank", side_effect=RuntimeError("boom")):
            search = self.run_for()
        self.assertEqual(search.status, "done")
        self.assertTrue(search.degraded)
        self.assertIn(degraded.RANKING_FAILED, search.facts["degraded_reasons"])
        totals = [r.total_price for r in search.results.order_by("rank")]
        self.assertEqual(totals, sorted(totals))
        self.assertTrue(search.results.get(rank=1).is_recommended)

    def test_fallback_respects_budget(self):
        self.set_priority("balanced", Decimal("27500"))
        with patch("recommender.services.rank", side_effect=RuntimeError("boom")):
            search = self.run_for()
        self.assertEqual(search.results.count(), 1)

    def test_message_for_ranking_failure(self):
        self.assertIn("отсортированы по итоговой цене", degraded.MESSAGES[degraded.RANKING_FAILED])

    def test_simple_rank_orders_by_total(self):
        items = ranking.simple_rank([
            {"id": 1, "price": Decimal("100"), "delivery_price": Decimal("50")},
            {"id": 2, "price": Decimal("120"), "delivery_price": None},
        ])
        self.assertEqual([i["id"] for i in items], [2, 1])
        self.assertEqual([i["rank"] for i in items], [1, 2])

    def test_recalculate_survives_ranking_failure(self):
        search = self.run_for()
        with patch("recommender.services.rank", side_effect=RuntimeError("boom")):
            ranking.recalculate(search, "speed")
        search.refresh_from_db()
        self.assertIn(degraded.RANKING_FAILED, search.facts["degraded_reasons"])
        self.assertEqual(search.results.count(), 3)


class StageErrorTests(RankingBase):
    def run_failing(self, target):
        search = SearchRequest.objects.create(user=self.user, raw_query="смартфон samsung", city=self.city)
        from .tasks import run_search
        with patch(target, side_effect=RuntimeError("boom")):
            run_search(str(search.id))
        search.refresh_from_db()
        return search

    def test_parse_stage(self):
        search = self.run_failing("search.tasks.parse_query")
        self.assertEqual(search.status, "failed")
        self.assertEqual(search.facts["error"]["stage"], "parse")

    def test_products_stage(self):
        search = self.run_failing("catalog.services.search_products")
        self.assertEqual(search.facts["error"]["stage"], "products")

    def test_offers_stage(self):
        with patch("catalog.services.search_products", return_value=[self.product]):
            search = self.run_failing("catalog.services.get_offers")
        self.assertEqual(search.facts["error"]["stage"], "offers")

    def test_ranking_stage(self):
        with patch("catalog.services.search_products", return_value=[self.product]), \
                patch("catalog.services.get_offers", return_value=list(self.offers)):
            search = self.run_failing("search.ranking.rank_and_save")
        self.assertEqual(search.facts["error"]["stage"], "ranking")

    def test_status_api_returns_details(self):
        search = self.run_failing("search.tasks.parse_query")
        self.client.force_login(self.user)
        data = self.client.get(reverse("search:status", args=[search.id])).json()
        self.assertEqual(data["status"], "failed")
        self.assertEqual(data["error_stage"], "parse")
        self.assertIn("Не удалось разобрать запрос", data["error"])

    def test_status_api_has_no_error_when_done(self):
        search = self.run_for()
        self.client.force_login(self.user)
        data = self.client.get(reverse("search:status", args=[search.id])).json()
        self.assertIsNone(data["error"])

    def test_unknown_stage_has_generic_message(self):
        self.assertEqual(degraded.stage_error("something"), degraded.STAGE_ERRORS["unknown"])


class RatingFilterSideEffectsTests(RankingBase):
    def test_shop_rating_not_changed_by_filter(self):
        search = self.run_for()
        self.client.force_login(self.user)
        self.client.get(reverse("search:results_api", args=[search.id]), {"rating_min": "4.5"})
        self.assertEqual(Shop.objects.get(pk=self.fast.pk).rating, Decimal("4.60"))

    def test_html_results_accept_rating_filter(self):
        search = self.run_for()
        self.client.force_login(self.user)
        response = self.client.get(reverse("search:results", args=[search.id]), {"rating_min": "4.5"})
        self.assertEqual(response.status_code, 200)

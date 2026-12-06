from decimal import Decimal

from django.urls import reverse

from .test_ranking import RankingBase


class ProfileBudgetTests(RankingBase):
    def open(self, search, **params):
        self.client.force_login(self.user)
        return self.client.get(reverse("search:results_api", args=[search.id]), params).json()

    def ids(self, data):
        return {i["offer_id"] for i in data["items"]}

    def test_budget_does_not_exclude_offers_from_search(self):
        self.set_priority("price", Decimal("27500"))
        search = self.run_for()
        self.assertEqual(search.results.count(), 3)

    def test_budget_is_default_max_price(self):
        self.set_priority("price", Decimal("27500"))
        data = self.open(self.run_for())
        self.assertEqual(data["default_price_max"], 27500.0)
        self.assertEqual(self.ids(data), {self.o_cheap.id})

    def test_changing_max_price_shows_more_offers(self):
        self.set_priority("price", Decimal("27500"))
        search = self.run_for()
        self.assertEqual(self.ids(self.open(search, price_max="29000")), {self.o_cheap.id, self.o_plain.id})
        self.assertEqual(self.ids(self.open(search, price_max="")), {self.o_cheap.id, self.o_plain.id, self.o_fast.id})

    def test_without_budget_nothing_is_filtered(self):
        data = self.open(self.run_for())
        self.assertIsNone(data["default_price_max"])
        self.assertEqual(len(data["items"]), 3)

    def test_price_from_query_beats_profile_budget(self):
        self.set_priority("price", Decimal("27500"))
        search = self.run_for(query="смартфон samsung до 29000")
        data = self.open(search)
        self.assertEqual(data["default_price_max"], 29000.0)
        self.assertEqual(self.ids(data), {self.o_cheap.id, self.o_plain.id})

    def test_budget_does_not_depend_on_other_filters(self):
        self.set_priority("price", Decimal("27500"))
        data = self.open(self.run_for(), sort="price")
        self.assertEqual(self.ids(data), {self.o_cheap.id})

    def test_warning_when_default_max_price_hides_everything(self):
        self.set_priority("price", Decimal("1000"))
        search = self.run_for()
        self.assertEqual(search.results.count(), 3)
        self.client.force_login(self.user)
        response = self.client.get(reverse("search:results", args=[search.id]))
        self.assertEqual(len(response.context["warnings"]), 1)
        self.assertIn("Макс. цена", response.context["warnings"][0])
        cleared = self.client.get(reverse("search:results", args=[search.id]), {"price_max": ""})
        self.assertEqual(cleared.context["warnings"], [])
        self.assertEqual(len(cleared.context["items"]), 3)

    def test_max_price_field_is_rendered_with_default(self):
        self.set_priority("price", Decimal("27500"))
        search = self.run_for()
        self.client.force_login(self.user)
        html = self.client.get(reverse("search:results", args=[search.id])).content.decode()
        self.assertIn('id="priceMax" value="27500"', html)

    def test_query_price_is_rendered_in_field(self):
        self.set_priority("price", Decimal("27500"))
        search = self.run_for(query="смартфон samsung до 29000")
        self.client.force_login(self.user)
        html = self.client.get(reverse("search:results", args=[search.id])).content.decode()
        self.assertIn('id="priceMax" value="29000"', html)

    def test_field_is_empty_without_budget(self):
        search = self.run_for()
        self.client.force_login(self.user)
        html = self.client.get(reverse("search:results", args=[search.id])).content.decode()
        self.assertIn('id="priceMax" value=""', html)

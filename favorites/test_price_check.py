from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.urls import reverse

from .models import Favorite, Notification, PriceChange
from .services import check_price_changes, check_shop_favorites
from .test_favorites import FavBase


class PriceCheckTests(FavBase):
    def setUp(self):
        super().setUp()
        self.user = self.make_user()
        self.client.force_login(self.user)
        self.add(offer_id=self.o_citi.id)
        self.favorite = Favorite.objects.get()

    def set_price(self, offer, price):
        offer.price = Decimal(price)
        offer.save()

    def test_no_change_creates_nothing(self):
        self.assertEqual(check_price_changes([self.product.id]), 0)
        self.assertEqual(PriceChange.objects.count(), 0)
        self.favorite.refresh_from_db()
        self.assertIsNone(self.favorite.price_changed_at)
        self.assertEqual(self.favorite.checked_price, Decimal("29500"))

    def test_change_marks_favorite_and_writes_record(self):
        self.set_price(self.o_citi, "27000")
        self.assertEqual(check_price_changes([self.product.id]), 1)
        self.favorite.refresh_from_db()
        self.assertIsNotNone(self.favorite.price_changed_at)
        change = PriceChange.objects.get()
        self.assertEqual((change.old_price, change.new_price), (Decimal("29500"), Decimal("27000")))
        self.assertEqual(change.user, self.user)
        self.assertEqual(change.difference, Decimal("-2500"))

    def test_notification_for_price_drop(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        note = Notification.objects.get()
        self.assertEqual(note.kind, "price_drop")
        self.assertIn("Цена снизилась", note.message)
        self.assertEqual(note.price, Decimal("27000"))
        self.favorite.refresh_from_db()
        self.assertEqual(self.favorite.last_notified_price, Decimal("27000"))

    def test_notification_for_price_rise(self):
        self.set_price(self.o_citi, "31000")
        check_price_changes([self.product.id])
        self.assertEqual(Notification.objects.get().kind, "price_change")

    def test_repeated_check_without_new_change_is_silent(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        self.assertEqual(check_price_changes([self.product.id]), 0)
        self.assertEqual(PriceChange.objects.count(), 1)

    def test_second_change_is_recorded_from_last_check(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        self.set_price(self.o_citi, "26000")
        check_price_changes([self.product.id])
        last = PriceChange.objects.first()
        self.assertEqual((last.old_price, last.new_price), (Decimal("27000"), Decimal("26000")))

    def test_mark_is_cleared_when_price_returns(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        self.set_price(self.o_citi, "29500")
        check_price_changes([self.product.id])
        self.favorite.refresh_from_db()
        self.assertIsNone(self.favorite.price_changed_at)

    def test_other_products_are_not_checked(self):
        self.set_price(self.o_citi, "27000")
        self.assertEqual(check_price_changes([self.other.id]), 0)
        self.assertEqual(PriceChange.objects.count(), 0)

    def test_all_products_when_no_ids_given(self):
        self.set_price(self.o_citi, "27000")
        self.assertEqual(check_price_changes(), 1)

    def test_guest_favorite_gets_mark_but_no_notification(self):
        Favorite.objects.all().delete()
        self.client.logout()
        self.add(offer_id=self.o_citi.id)
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        self.assertEqual(PriceChange.objects.count(), 1)
        self.assertEqual(Notification.objects.count(), 0)
        self.assertIsNotNone(Favorite.objects.get().price_changed_at)

    def test_inactive_offer_without_price_is_skipped(self):
        Favorite.objects.all().delete()
        self.add(product=self.other)
        self.o_other.is_active = False
        self.o_other.save()
        self.assertEqual(check_price_changes([self.other.id]), 0)

    def test_check_shop_favorites_only_for_that_shop(self):
        self.set_price(self.o_citi, "27000")
        self.assertEqual(check_shop_favorites(self.dns), 1)

    def test_command(self):
        self.set_price(self.o_citi, "27000")
        out = StringIO()
        call_command("check_favorite_prices", stdout=out)
        self.assertIn("1", out.getvalue())
        self.assertEqual(PriceChange.objects.count(), 1)


class PriceLabelTests(PriceCheckTests):
    def rows(self):
        return self.client.get(reverse("favorites:list")).context["rows"]

    def test_no_mark_before_check(self):
        self.set_price(self.o_citi, "27000")
        self.assertFalse(self.rows()[0]["changed"])

    def test_mark_after_check(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        row = self.rows()[0]
        self.assertTrue(row["changed"])
        self.assertEqual(row["changed_text"], "было 29\u00a0500 ₽, стало 27\u00a0000 ₽")
        self.assertIsNotNone(row["changed_at"])

    def test_counter_in_context(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        self.assertEqual(self.client.get(reverse("favorites:list")).context["changed_count"], 1)

    def test_mark_disappears_when_price_returns(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        self.set_price(self.o_citi, "29500")
        check_price_changes([self.product.id])
        self.assertFalse(self.rows()[0]["changed"])

    def test_notification_page_lists_message(self):
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        html = self.client.get(reverse("favorites:notifications")).content.decode()
        self.assertIn("Цена снизилась", html)


class AdminTests(PriceCheckTests):
    def test_admin_lists_price_changes(self):
        admin = self.make_user("root")
        admin.is_staff = admin.is_superuser = True
        admin.save()
        self.client.force_login(admin)
        self.set_price(self.o_citi, "27000")
        check_price_changes([self.product.id])
        page = self.client.get("/admin/favorites/pricechange/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Samsung Galaxy A55")

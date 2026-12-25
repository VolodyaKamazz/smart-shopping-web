from django.test import TestCase
from django.urls import reverse

from accounts import confirmation

from accounts.models import User
from catalog.models import Category, Product

from .models import Favorite

PASSWORD = "Str0ng-pass-123"


class FavoritesTransferTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Смартфоны", slug="phones")
        self.p1 = Product.objects.create(category=category, name="Телефон 1")
        self.p2 = Product.objects.create(category=category, name="Телефон 2")
        self.user = User.objects.create_user("fan", "fan@example.com", PASSWORD)

    def add(self, *products):
        for product in products:
            self.client.post(reverse("favorites:toggle", args=[product.pk]))

    def login(self, **extra):
        return self.client.post(reverse("accounts:login"), {"username": "fan", "password": PASSWORD}, **extra)

    def test_login_moves_favorites_and_shows_message(self):
        self.add(self.p1, self.p2)
        r = self.login(follow=True)
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 2)
        self.assertContains(r, "Товаров из избранного перенесено в ваш аккаунт: 2")

    def test_duplicate_is_not_counted(self):
        Favorite.objects.create(user=self.user, product=self.p1)
        self.add(self.p1, self.p2)
        r = self.login(follow=True)
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 2)
        self.assertContains(r, "перенесено в ваш аккаунт: 1")

    def test_registration_moves_favorites(self):
        self.add(self.p2)
        self.client.post(reverse("accounts:register"), {
            "username": "newbie", "email": "newbie@example.com", "password1": PASSWORD, "password2": PASSWORD})
        token = confirmation.make_token(User.objects.get(username="newbie"))
        self.client.get(reverse("accounts:confirm_email", args=[token]))
        newbie = User.objects.get(username="newbie")
        self.assertEqual(list(Favorite.objects.filter(user=newbie).values_list("product_id", flat=True)), [self.p2.pk])

    def test_no_message_without_favorites(self):
        self.assertNotContains(self.login(follow=True), "Товаров из избранного")

    def test_cabinet_shows_moved_favorites(self):
        self.add(self.p1)
        self.login()
        response = self.client.get(reverse("accounts:cabinet"))
        self.assertEqual([f.product for f in response.context["favorites"]], [self.p1])

    def test_history_and_favorites_move_together(self):
        self.add(self.p1)
        self.client.post(reverse("search:start"), {"query": "ноутбук"})
        r = self.login(follow=True)
        self.assertContains(r, "Запросов перенесено в ваш аккаунт: 1")
        self.assertContains(r, "Товаров из избранного перенесено в ваш аккаунт: 1")

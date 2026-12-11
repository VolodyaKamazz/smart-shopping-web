from django.core.management.base import BaseCommand

from catalog.models import Product, Shop
from reviews.models import Review

SAMPLES = [
    ("Анна", 5, "Пришёл быстро, всё соответствует описанию. Пользуюсь неделю, замечаний нет."),
    ("Игорь", 4, "Хороший товар за свои деньги. Упаковка была слегка помята, но сам товар целый."),
    ("Мария", 5, "Брала по акции, цена приятно удивила. Магазин ответил на вопросы за пару минут."),
    ("Сергей", 3, "В целом нормально, но доставка задержалась на два дня."),
    ("Ольга", 4, "Рекомендую. Работает без нареканий, гарантию оформили без проблем."),
    ("Дмитрий", 2, "Ожидал большего: комплектация скромнее, чем на фото."),
]


class Command(BaseCommand):
    help = "Создаёт демонстрационные отзывы для товаров, у которых их ещё нет"

    def handle(self, *args, **options):
        shops = list(Shop.objects.filter(is_active=True).order_by("id"))
        created = 0
        for product in Product.objects.filter(offers__isnull=False).distinct().order_by("id"):
            if Review.objects.filter(product=product).exists():
                continue
            start = product.id % len(SAMPLES)
            for step in range(3 + product.id % 3):
                author, rating, text = SAMPLES[(start + step) % len(SAMPLES)]
                shop = shops[(product.id + step) % len(shops)] if shops else None
                Review.objects.create(product=product, shop=shop, author_name=author, rating=rating, text=text)
                created += 1
        if not created and not Product.objects.filter(offers__isnull=False).exists():
            self.stdout.write("Нет товаров с предложениями: сначала выполните import_feeds")
            return
        self.stdout.write(f"Создано отзывов: {created}")

from django.core.management.base import BaseCommand

from favorites.services import check_price_changes


class Command(BaseCommand):
    help = "Повторно проверяет цены товаров в избранном и отмечает изменившиеся"

    def handle(self, *args, **options):
        changed = check_price_changes()
        self.stdout.write(f"Изменилась цена у записей избранного: {changed}")

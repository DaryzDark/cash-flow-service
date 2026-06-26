
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction as db_transaction

from cashflow.models import (
    Category,
    OperationType,
    Status,
    Subcategory,
    Transaction,
)

HIERARCHY = {
    "Списание": {
        "Инфраструктура": ["VPS", "Proxy"],
        "Маркетинг": ["Farpost", "Avito"],
    },
    "Пополнение": {
        "Продажи": ["Услуги", "Товары"],
    },
}

STATUSES = ["Бизнес", "Личное", "Налог"]


class Command(BaseCommand):
    help = "Наполняет БД статусами, типами, категориями, подкатегориями и примерами записей."

    @db_transaction.atomic
    def handle(self, *args, **options):
        statuses = {
            name: Status.objects.get_or_create(name=name)[0] for name in STATUSES
        }

        types, categories, subcategories = {}, {}, {}
        for type_name, cats in HIERARCHY.items():
            op_type = OperationType.objects.get_or_create(name=type_name)[0]
            types[type_name] = op_type
            for cat_name, subs in cats.items():
                category = Category.objects.get_or_create(
                    name=cat_name, type=op_type
                )[0]
                categories[cat_name] = category
                for sub_name in subs:
                    subcategories[sub_name] = Subcategory.objects.get_or_create(
                        name=sub_name, category=category
                    )[0]

        self._seed_examples(statuses, types, categories, subcategories)

        self.stdout.write(self.style.SUCCESS("Справочники и примеры записей загружены."))

    def _seed_examples(self, statuses, types, categories, subcategories):
        """Создаёт несколько примеров записей, если их ещё нет."""
        if Transaction.objects.exists():
            return

        today = date.today()
        examples = [
            (today, "Бизнес", "Списание", "Инфраструктура", "VPS", "1500.00", "Аренда сервера"),
            (today - timedelta(days=3), "Бизнес", "Списание", "Маркетинг", "Avito", "3200.50", "Реклама"),
            (today - timedelta(days=7), "Личное", "Пополнение", "Продажи", "Услуги", "50000.00", ""),
        ]
        for occurred_on, st, tp, cat, sub, amount, comment in examples:
            Transaction.objects.create(
                occurred_on=occurred_on,
                status=statuses[st],
                type=types[tp],
                category=categories[cat],
                subcategory=subcategories[sub],
                amount=Decimal(amount),
                comment=comment,
            )

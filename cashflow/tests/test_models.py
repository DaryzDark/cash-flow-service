"""Тесты валидации модели Transaction (логические зависимости и сумма)."""
from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from cashflow.models import Category, OperationType, Status, Subcategory, Transaction


class TransactionModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.status = Status.objects.create(name="Бизнес")
        cls.spend = OperationType.objects.create(name="Списание")
        cls.income = OperationType.objects.create(name="Пополнение")
        cls.marketing = Category.objects.create(name="Маркетинг", type=cls.spend)
        cls.sales = Category.objects.create(name="Продажи", type=cls.income)
        cls.avito = Subcategory.objects.create(name="Avito", category=cls.marketing)

    def _build(self, **overrides):
        data = dict(
            occurred_on=date.today(),
            status=self.status,
            type=self.spend,
            category=self.marketing,
            subcategory=self.avito,
            amount=Decimal("100.00"),
        )
        data.update(overrides)
        return Transaction(**data)

    def test_valid_transaction_passes(self):
        self._build().full_clean()  # не должно бросать исключение

    def test_category_must_match_type(self):
        tx = self._build(type=self.income)  # категория Маркетинг не из типа Пополнение
        with self.assertRaises(ValidationError) as ctx:
            tx.clean()
        self.assertIn("category", ctx.exception.message_dict)

    def test_subcategory_must_match_category(self):
        tx = self._build(category=self.sales)  # Avito не из категории Продажи
        with self.assertRaises(ValidationError) as ctx:
            tx.clean()
        self.assertIn("subcategory", ctx.exception.message_dict)

    def test_amount_must_be_positive(self):
        tx = self._build(amount=Decimal("0"))
        with self.assertRaises(ValidationError) as ctx:
            tx.full_clean()
        self.assertIn("amount", ctx.exception.message_dict)

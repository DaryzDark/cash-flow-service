"""Тесты API: CRUD, валидация зависимостей, фильтрация, каскад, защита удаления."""
from datetime import date, timedelta
from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from cashflow.models import Category, OperationType, Status, Subcategory, Transaction


class CashflowAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.status_biz = Status.objects.create(name="Бизнес")
        cls.status_personal = Status.objects.create(name="Личное")
        cls.spend = OperationType.objects.create(name="Списание")
        cls.income = OperationType.objects.create(name="Пополнение")
        cls.marketing = Category.objects.create(name="Маркетинг", type=cls.spend)
        cls.sales = Category.objects.create(name="Продажи", type=cls.income)
        cls.avito = Subcategory.objects.create(name="Avito", category=cls.marketing)
        cls.uslugi = Subcategory.objects.create(name="Услуги", category=cls.sales)

    def _payload(self, **overrides):
        data = dict(
            occurred_on=str(date.today()),
            status=self.status_biz.id,
            type=self.spend.id,
            category=self.marketing.id,
            subcategory=self.avito.id,
            amount="100.00",
        )
        data.update(overrides)
        return data

    # --- Создание -----------------------------------------------------------
    def test_create_valid(self):
        resp = self.client.post("/api/transactions/", self._payload())
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Transaction.objects.count(), 1)

    def test_status_is_optional(self):
        resp = self.client.post("/api/transactions/", self._payload(status=""))
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_required_fields(self):
        resp = self.client.post("/api/transactions/", {"comment": "без обязательных"})
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        for field in ("amount", "type", "category", "subcategory"):
            self.assertIn(field, resp.data)

    def test_amount_must_be_positive(self):
        resp = self.client.post("/api/transactions/", self._payload(amount="0"))
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("amount", resp.data)

    # --- Логические зависимости --------------------------------------------
    def test_category_must_match_type(self):
        resp = self.client.post("/api/transactions/", self._payload(type=self.income.id))
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("category", resp.data)

    def test_subcategory_must_match_category(self):
        resp = self.client.post(
            "/api/transactions/", self._payload(subcategory=self.uslugi.id)
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("subcategory", resp.data)

    # --- Фильтрация ---------------------------------------------------------
    def test_filter_by_status_and_date_range(self):
        old = Transaction.objects.create(
            occurred_on=date.today() - timedelta(days=10),
            status=self.status_biz, type=self.spend, category=self.marketing,
            subcategory=self.avito, amount=Decimal("10"),
        )
        recent = Transaction.objects.create(
            occurred_on=date.today(),
            status=self.status_personal, type=self.spend, category=self.marketing,
            subcategory=self.avito, amount=Decimal("20"),
        )

        # Фильтр по статусу
        resp = self.client.get(f"/api/transactions/?status={self.status_personal.id}")
        ids = [r["id"] for r in resp.data["results"]]
        self.assertEqual(ids, [recent.id])

        # Фильтр по диапазону дат (только сегодня)
        today = str(date.today())
        resp = self.client.get(f"/api/transactions/?date_from={today}&date_to={today}")
        ids = [r["id"] for r in resp.data["results"]]
        self.assertIn(recent.id, ids)
        self.assertNotIn(old.id, ids)

    # --- Каскад -------------------------------------------------------------
    def test_categories_filtered_by_type(self):
        resp = self.client.get(f"/api/categories/?type={self.spend.id}")
        names = [c["name"] for c in resp.data["results"]]
        self.assertEqual(names, ["Маркетинг"])

    def test_subcategories_filtered_by_category(self):
        resp = self.client.get(f"/api/subcategories/?category={self.marketing.id}")
        names = [s["name"] for s in resp.data["results"]]
        self.assertEqual(names, ["Avito"])

    # --- Каскадное удаление справочников ------------------------------------
    def test_delete_type_cascades_transactions(self):
        """Удаление типа удаляет связанные записи (тип обязателен)."""
        tx = Transaction.objects.create(
            occurred_on=date.today(), status=self.status_biz, type=self.spend,
            category=self.marketing, subcategory=self.avito, amount=Decimal("5"),
        )
        resp = self.client.delete(f"/api/types/{self.spend.id}/")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(OperationType.objects.filter(id=self.spend.id).exists())
        self.assertFalse(Transaction.objects.filter(id=tx.id).exists())

    def test_delete_status_keeps_transaction(self):
        """Удаление статуса не удаляет запись, а очищает у неё статус (SET_NULL)."""
        tx = Transaction.objects.create(
            occurred_on=date.today(), status=self.status_biz, type=self.spend,
            category=self.marketing, subcategory=self.avito, amount=Decimal("5"),
        )
        resp = self.client.delete(f"/api/statuses/{self.status_biz.id}/")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        tx.refresh_from_db()
        self.assertIsNone(tx.status_id)

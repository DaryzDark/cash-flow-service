from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Status(models.Model):

    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "Статус"
        verbose_name_plural = "Статусы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class OperationType(models.Model):

    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "Тип"
        verbose_name_plural = "Типы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Category(models.Model):

    name = models.CharField("Название", max_length=100)
    type = models.ForeignKey(
        OperationType,
        verbose_name="Тип",
        related_name="categories",
        on_delete=models.CASCADE
    )

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["type", "name"], name="unique_category_per_type"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.type.name})"


class Subcategory(models.Model):
    """Подкатегория, привязанная к категории."""

    name = models.CharField("Название", max_length=100)
    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        related_name="subcategories",
        on_delete=models.CASCADE
    )

    class Meta:
        verbose_name = "Подкатегория"
        verbose_name_plural = "Подкатегории"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["category", "name"], name="unique_subcategory_per_category"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class Transaction(models.Model):
    """Запись о движении денежных средств."""

    occurred_on = models.DateField(
        "Дата",
        default=date.today,
        help_text="Заполняется автоматически, но может быть изменена вручную.",
    )

    status = models.ForeignKey(
        Status,
        verbose_name="Статус",
        related_name="transactions",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    type = models.ForeignKey(
        OperationType,
        verbose_name="Тип",
        related_name="transactions",
        on_delete=models.CASCADE,
    )
    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        related_name="transactions",
        on_delete=models.CASCADE,
    )
    subcategory = models.ForeignKey(
        Subcategory,
        verbose_name="Подкатегория",
        related_name="transactions",
        on_delete=models.CASCADE,
    )
    amount = models.DecimalField(
        "Сумма",
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"), message="Сумма должна быть больше нуля.")
        ],
    )
    comment = models.TextField("Комментарий", blank=True)

    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Запись ДДС"
        verbose_name_plural = "Записи ДДС"
        ordering = ["-occurred_on", "-id"]

    def __str__(self):
        return f"{self.occurred_on} — {self.type} — {self.amount} ₽"

    def clean(self):
        errors = {}
        if self.type_id and self.category_id and self.category.type_id != self.type_id:
            errors["category"] = "Категория не относится к выбранному типу."
        if (
            self.category_id
            and self.subcategory_id
            and self.subcategory.category_id != self.category_id
        ):
            errors["subcategory"] = "Подкатегория не относится к выбранной категории."
        if errors:
            raise ValidationError(errors)

from rest_framework import serializers

from .models import Category, OperationType, Status, Subcategory, Transaction


class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = ["id", "name"]


class OperationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperationType
        fields = ["id", "name"]


class CategorySerializer(serializers.ModelSerializer):
    type_name = serializers.CharField(source="type.name", read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "type", "type_name"]


class SubcategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    type = serializers.IntegerField(source="category.type_id", read_only=True)

    class Meta:
        model = Subcategory
        fields = ["id", "name", "category", "category_name", "type"]


class TransactionSerializer(serializers.ModelSerializer):
    status_name = serializers.CharField(source="status.name", read_only=True, default=None)
    type_name = serializers.CharField(source="type.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    subcategory_name = serializers.CharField(
        source="subcategory.name", read_only=True
    )

    class Meta:
        model = Transaction
        fields = [
            "id",
            "occurred_on",
            "status",
            "status_name",
            "type",
            "type_name",
            "category",
            "category_name",
            "subcategory",
            "subcategory_name",
            "amount",
            "comment",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        type_ = attrs.get("type") or getattr(self.instance, "type", None)
        category = attrs.get("category") or getattr(self.instance, "category", None)
        subcategory = attrs.get("subcategory") or getattr(
            self.instance, "subcategory", None
        )

        errors = {}
        if type_ and category and category.type_id != type_.id:
            errors["category"] = "Категория не относится к выбранному типу."
        if category and subcategory and subcategory.category_id != category.id:
            errors["subcategory"] = "Подкатегория не относится к выбранной категории."
        if errors:
            raise serializers.ValidationError(errors)
        return attrs

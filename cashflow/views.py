from rest_framework import viewsets

from .filters import TransactionFilter
from .models import Category, OperationType, Status, Subcategory, Transaction
from .serializers import (
    CategorySerializer,
    OperationTypeSerializer,
    StatusSerializer,
    SubcategorySerializer,
    TransactionSerializer,
)


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer


class OperationTypeViewSet(viewsets.ModelViewSet):
    queryset = OperationType.objects.all()
    serializer_class = OperationTypeSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.select_related("type").all()
    serializer_class = CategorySerializer
    filterset_fields = ["type"]


class SubcategoryViewSet(viewsets.ModelViewSet):
    queryset = Subcategory.objects.select_related("category").all()
    serializer_class = SubcategorySerializer
    filterset_fields = ["category"]


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.select_related(
        "status", "type", "category", "subcategory"
    ).all()
    serializer_class = TransactionSerializer
    filterset_class = TransactionFilter

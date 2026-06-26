from django.urls import path

from . import views

urlpatterns = [
    path("", views.TransactionListView.as_view(), name="transaction-list"),
    path(
        "transactions/new/",
        views.TransactionFormView.as_view(),
        name="transaction-create",
    ),
    path(
        "transactions/<int:pk>/edit/",
        views.TransactionFormView.as_view(),
        name="transaction-edit",
    ),
    path("references/", views.ReferencesView.as_view(), name="references"),
]

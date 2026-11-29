from django.urls import path

from .views import (
    ExpenseBalanceView,
    ExpenseListCreateView,
    SettlementCreateView,
)

urlpatterns = [
    path(
        "trips/<int:trip_id>/expenses/",
        ExpenseListCreateView.as_view(),
        name="expense-list-create",
    ),
    path(
        "trips/<int:trip_id>/balances/",
        ExpenseBalanceView.as_view(),
        name="expense-balances",
    ),
    path(
        "trips/<int:trip_id>/settlements/",
        SettlementCreateView.as_view(),
        name="settlement-create",
    ),
]
from django.urls import path

from .views import ExpenseBalanceView, ExpenseListCreateView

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
]
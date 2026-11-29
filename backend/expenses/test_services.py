from datetime import date
from decimal import Decimal

import pytest

from trips.models import Trip, TripMember

from .models import Expense, ExpenseShare
from .services import calculate_balances, calculate_transfers


@pytest.mark.django_db
def test_calculate_balances(django_user_model):
    trip = Trip.objects.create(
        title="Vienna",
        start_date=date(2027, 1, 2),
        end_date=date(2027, 1, 10),
    )

    members = []

    for username in ["user1", "user2", "user3"]:
        user = django_user_model.objects.create_user(
            username=username,
        )

        member = TripMember.objects.create(
            trip=trip,
            user=user,
        )

        members.append(member)

    expense = Expense.objects.create(
        trip=trip,
        title="Dinner",
        amount=Decimal("300.00"),
        paid_by=members[0],
    )

    for member in members:
        ExpenseShare.objects.create(
            expense=expense,
            member=member,
            amount=Decimal("100.00"),
        )

    balances = calculate_balances(trip)

    result = {
        item["member"]: item["balance"]
        for item in balances
    }

    assert result[members[0].id] == Decimal("200.00")
    assert result[members[1].id] == Decimal("-100.00")
    assert result[members[2].id] == Decimal("-100.00")
    assert sum(result.values()) == Decimal("0.00")

def test_calculate_transfers():
    balances = [
        {"member": 1, "balance": Decimal("200.00")},
        {"member": 2, "balance": Decimal("-100.00")},
        {"member": 3, "balance": Decimal("-100.00")},
    ]

    transfers = calculate_transfers(balances)

    assert len(transfers) == 2
    assert sum(t["amount"] for t in transfers) == Decimal("200.00")

    for transfer in transfers:
        assert transfer["to_member"] == 1
        assert transfer["amount"] == Decimal("100.00")


def test_minimum_transfers():
    balances = [
        {"member": 1, "balance": Decimal("-8.00")},
        {"member": 2, "balance": Decimal("-7.00")},
        {"member": 3, "balance": Decimal("-5.00")},
        {"member": 4, "balance": Decimal("12.00")},
        {"member": 5, "balance": Decimal("8.00")},
    ]

    transfers = calculate_transfers(balances)

    assert len(transfers) == 3

    result = {
        item["member"]: item["balance"]
        for item in balances
    }

    for transfer in transfers:
        result[transfer["from_member"]] += transfer["amount"]
        result[transfer["to_member"]] -= transfer["amount"]

    assert all(value == 0 for value in result.values())


def test_no_debts():
    balances = [
        {"member": 1, "balance": Decimal("0.00")},
        {"member": 2, "balance": Decimal("0.00")},
    ]

    assert calculate_transfers(balances) == []
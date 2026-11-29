from datetime import date
from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction

from trips.models import Trip, TripMember

from .models import Expense, ExpenseShare, Settlement
from .services import calculate_balances, calculate_transfers


@pytest.fixture
def settlement_data(django_user_model):
    trip = Trip.objects.create(
        title="Vienna",
        start_date=date(2027, 1, 2),
        end_date=date(2027, 1, 10),
    )

    user1 = django_user_model.objects.create_user(
        username="user1",
    )
    user2 = django_user_model.objects.create_user(
        username="user2",
    )

    member1 = TripMember.objects.create(
        trip=trip,
        user=user1,
    )
    member2 = TripMember.objects.create(
        trip=trip,
        user=user2,
    )

    return trip, member1, member2


@pytest.mark.django_db
def test_create_settlement(settlement_data):
    trip, member1, member2 = settlement_data

    settlement = Settlement.objects.create(
        trip=trip,
        from_member=member1,
        to_member=member2,
        amount=Decimal("100.00"),
    )

    assert Settlement.objects.count() == 1
    assert settlement.amount == Decimal("100.00")
    assert settlement.from_member == member1
    assert settlement.to_member == member2
    assert settlement.created_at is not None


@pytest.mark.django_db
@pytest.mark.parametrize("amount", ["-100.00", "0.00"])
def test_invalid_settlement_amount(settlement_data, amount):
    trip, member1, member2 = settlement_data

    with pytest.raises(IntegrityError), transaction.atomic():
        Settlement.objects.create(
            trip=trip,
            from_member=member1,
            to_member=member2,
            amount=Decimal(amount),
        )


@pytest.mark.django_db
def test_settlement_to_self(settlement_data):
    trip, member1, _ = settlement_data

    with pytest.raises(IntegrityError), transaction.atomic():
        Settlement.objects.create(
            trip=trip,
            from_member=member1,
            to_member=member1,
            amount=Decimal("100.00"),
        )
@pytest.fixture
def expense_with_debt(settlement_data):
    trip, member1, member2 = settlement_data

    expense = Expense.objects.create(
        trip=trip,
        title="Hotel",
        amount=Decimal("400.00"),
        paid_by=member1,
    )

    for member in [member1, member2]:
        ExpenseShare.objects.create(
            expense=expense,
            member=member,
            amount=Decimal("200.00"),
        )

    return trip, member1, member2

@pytest.mark.django_db
def test_partial_settlement(expense_with_debt):
    trip, member1, member2 = expense_with_debt

    Settlement.objects.create(
        trip=trip,
        from_member=member2,
        to_member=member1,
        amount=Decimal("100.00"),
    )

    balances = calculate_balances(trip)

    result = {
        item["member"]: item["balance"]
        for item in balances
    }

    assert result[member1.id] == Decimal("100.00")
    assert result[member2.id] == Decimal("-100.00")

    transfers = calculate_transfers(balances)

    assert len(transfers) == 1
    assert transfers[0]["amount"] == Decimal("100.00")
    assert transfers[0]["from_member"] == member2.id
    assert transfers[0]["to_member"] == member1.id

@pytest.mark.django_db
def test_full_settlement(expense_with_debt):
    trip, member1, member2 = expense_with_debt

    Settlement.objects.create(
        trip=trip,
        from_member=member2,
        to_member=member1,
        amount=Decimal("200.00"),
    )

    balances = calculate_balances(trip)

    for member in balances:
        assert member["balance"] == Decimal("0.00")

    assert calculate_transfers(balances) == []
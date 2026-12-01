from datetime import date
from decimal import Decimal

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from trips.models import Trip, TripMember

from .models import Expense, Settlement


@pytest.fixture
def trip_data(django_user_model):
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

    client = APIClient()
    token = AccessToken.for_user(members[0].user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    url = f"/api/trips/{trip.id}/expenses/"

    return client, url, members


@pytest.mark.django_db
def test_create_expense(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "300.00",
        "paid_by": members[0].id,
        "participants": [member.id for member in members],
    }, format="json")

    assert response.status_code == 201

    expense = Expense.objects.get()

    assert expense.amount == Decimal("300.00")
    assert expense.shares.count() == 3

    for share in expense.shares.all():
        assert share.amount == Decimal("100.00")


@pytest.mark.django_db
def test_expense_rounding(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Taxi",
        "amount": "100.00",
        "paid_by": members[0].id,
        "participants": [member.id for member in members],
    }, format="json")

    assert response.status_code == 201

    expense = Expense.objects.get()

    amounts = sorted(
        share.amount for share in expense.shares.all()
    )

    assert amounts == [
        Decimal("33.33"),
        Decimal("33.33"),
        Decimal("33.34"),
    ]
    assert sum(amounts) == expense.amount


@pytest.mark.django_db
def test_list_expenses(trip_data):
    client, url, members = trip_data

    Expense.objects.create(
        trip=members[0].trip,
        title="Hotel",
        amount=Decimal("500.00"),
        paid_by=members[0],
    )

    response = client.get(url)

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["title"] == "Hotel"


@pytest.mark.django_db
def test_negative_amount(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "-100.00",
        "paid_by": members[0].id,
        "participants": [members[0].id],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0


@pytest.mark.django_db
def test_duplicate_participants(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "participants": [members[0].id, members[0].id],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0


@pytest.mark.django_db
def test_unauthenticated_access(trip_data):
    _, url, _ = trip_data

    client = APIClient()
    response = client.get(url)

    assert response.status_code == 401


@pytest.mark.django_db
def test_outsider_access(trip_data, django_user_model):
    _, url, members = trip_data

    user = django_user_model.objects.create_user(
        username="outsider",
    )

    client = APIClient()
    token = AccessToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    assert client.get(url).status_code == 404

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "participants": [members[0].id],
    }, format="json")

    assert response.status_code == 404
    assert Expense.objects.count() == 0

@pytest.mark.django_db
def test_get_balances(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "300.00",
        "paid_by": members[0].id,
        "participants": [member.id for member in members],
    }, format="json")

    assert response.status_code == 201

    trip_id = members[0].trip_id
    response = client.get(f"/api/trips/{trip_id}/balances/")

    assert response.status_code == 200

    balances = response.data["balances"]
    transfers = response.data["transfers"]

    result = {
        item["member"]: item["balance"]
        for item in balances
    }

    assert result[members[0].id] == Decimal("200.00")
    assert result[members[1].id] == Decimal("-100.00")
    assert result[members[2].id] == Decimal("-100.00")
    assert len(transfers) == 2

@pytest.mark.django_db
def test_empty_balances(trip_data):
    client, _, members = trip_data

    trip_id = members[0].trip_id
    response = client.get(f"/api/trips/{trip_id}/balances/")

    assert response.status_code == 200
    assert response.data["transfers"] == []

    for member in response.data["balances"]:
        assert member["balance"] == Decimal("0.00")

@pytest.mark.django_db
def test_balances_unauthenticated(trip_data):
    _, _, members = trip_data

    client = APIClient()
    trip_id = members[0].trip_id

    response = client.get(f"/api/trips/{trip_id}/balances/")

    assert response.status_code == 401


@pytest.mark.django_db
def test_balances_outsider(trip_data, django_user_model):
    _, _, members = trip_data

    user = django_user_model.objects.create_user(
        username="outsider",
    )

    client = APIClient()
    token = AccessToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    trip_id = members[0].trip_id
    response = client.get(f"/api/trips/{trip_id}/balances/")

    assert response.status_code == 404

@pytest.fixture
def settlement_api_data(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Hotel",
        "amount": "300.00",
        "paid_by": members[0].id,
        "participants": [member.id for member in members],
    }, format="json")

    assert response.status_code == 201

    token = AccessToken.for_user(members[1].user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    trip_id = members[0].trip_id
    url = f"/api/trips/{trip_id}/settlements/"

    return client, url, members
@pytest.mark.django_db
def test_create_settlement_api(settlement_api_data):
    client, url, members = settlement_api_data

    response = client.post(url, {
        "from_member": members[1].id,
        "to_member": members[0].id,
        "amount": "100.00",
    }, format="json")

    assert response.status_code == 201
    assert Settlement.objects.count() == 1

    settlement = Settlement.objects.get()

    assert settlement.amount == Decimal("100.00")
    assert settlement.from_member == members[1]
    assert settlement.to_member == members[0]

    trip_id = members[0].trip_id
    response = client.get(f"/api/trips/{trip_id}/balances/")

    assert response.status_code == 200

    result = {
        item["member"]: item["balance"]
        for item in response.data["balances"]
    }

    assert result[members[0].id] == Decimal("100.00")
    assert result[members[1].id] == Decimal("0.00")
    assert result[members[2].id] == Decimal("-100.00")
@pytest.mark.django_db
@pytest.mark.parametrize("amount", [
    "0.00",
    "-50.00",
    "150.00",
])
def test_invalid_settlement_api_amount(
    settlement_api_data, amount
):
    client, url, members = settlement_api_data

    response = client.post(url, {
        "from_member": members[1].id,
        "to_member": members[0].id,
        "amount": amount,
    }, format="json")

    assert response.status_code == 400
    assert Settlement.objects.count() == 0
@pytest.mark.django_db
def test_settle_another_members_debt(settlement_api_data):
    client, url, members = settlement_api_data

    response = client.post(url, {
        "from_member": members[2].id,
        "to_member": members[0].id,
        "amount": "100.00",
    }, format="json")

    assert response.status_code == 400
    assert Settlement.objects.count() == 0
@pytest.mark.django_db
def test_settlement_unauthenticated(settlement_api_data):
    _, url, members = settlement_api_data

    client = APIClient()

    response = client.post(url, {
        "from_member": members[1].id,
        "to_member": members[0].id,
        "amount": "100.00",
    }, format="json")

    assert response.status_code == 401
    assert Settlement.objects.count() == 0
@pytest.mark.django_db
def test_settlement_outsider(
    settlement_api_data, django_user_model
):
    client, url, members = settlement_api_data

    user = django_user_model.objects.create_user(
        username="outsider",
    )

    token = AccessToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = client.post(url, {
        "from_member": members[1].id,
        "to_member": members[0].id,
        "amount": "100.00",
    }, format="json")

    assert response.status_code == 404
    
@pytest.mark.django_db
def test_duplicate_settlement(settlement_api_data):
    client, url, members = settlement_api_data

    data = {
        "from_member": members[1].id,
        "to_member": members[0].id,
        "amount": "100.00",
    }

    first_response = client.post(
        url, data, format="json"
    )

    assert first_response.status_code == 201

    second_response = client.post(
        url, data, format="json"
    )

    assert second_response.status_code == 400
    assert Settlement.objects.count() == 1

@pytest.mark.django_db
def test_create_custom_expense(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Hotel",
        "amount": "1000.00",
        "paid_by": members[0].id,
        "custom_shares": [
            {
                "member": members[0].id,
                "amount": "500.00",
            },
            {
                "member": members[1].id,
                "amount": "300.00",
            },
            {
                "member": members[2].id,
                "amount": "200.00",
            },
        ],
    }, format="json")

    assert response.status_code == 201

    expense = Expense.objects.get()

    assert expense.shares.count() == 3

    assert expense.shares.get(
        member=members[0]
    ).amount == Decimal("500.00")

    assert expense.shares.get(
        member=members[1]
    ).amount == Decimal("300.00")

    assert expense.shares.get(
        member=members[2]
    ).amount == Decimal("200.00")

@pytest.mark.django_db
@pytest.mark.parametrize("amount", [
    "50.00",
    "150.00",
    "-10.00",
    "100.001",
])
def test_invalid_custom_share_amount(trip_data, amount):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "custom_shares": [
            {
                "member": members[0].id,
                "amount": amount,
            },
        ],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0

@pytest.mark.django_db
def test_duplicate_custom_share_members(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "custom_shares": [
            {
                "member": members[0].id,
                "amount": "50.00",
            },
            {
                "member": members[0].id,
                "amount": "50.00",
            },
        ],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0

@pytest.mark.django_db
def test_custom_share_member_from_another_trip(trip_data):
    client, url, members = trip_data

    another_trip = Trip.objects.create(
        title="Paris",
        start_date=date(2027, 2, 1),
        end_date=date(2027, 2, 5),
    )

    another_member = TripMember.objects.create(
        trip=another_trip,
        user=members[1].user,
    )

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "custom_shares": [
            {
                "member": another_member.id,
                "amount": "100.00",
            },
        ],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0

@pytest.mark.django_db
def test_missing_split_method(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0


@pytest.mark.django_db
def test_both_split_methods(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "participants": [members[0].id],
        "custom_shares": [
            {
                "member": members[0].id,
                "amount": "100.00",
            },
        ],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0


@pytest.mark.django_db
def test_empty_custom_shares(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Dinner",
        "amount": "100.00",
        "paid_by": members[0].id,
        "custom_shares": [],
    }, format="json")

    assert response.status_code == 400
    assert Expense.objects.count() == 0

@pytest.mark.django_db
def test_custom_expense_balances(trip_data):
    client, url, members = trip_data

    response = client.post(url, {
        "title": "Hotel",
        "amount": "1000.00",
        "paid_by": members[0].id,
        "custom_shares": [
            {
                "member": members[0].id,
                "amount": "500.00",
            },
            {
                "member": members[1].id,
                "amount": "300.00",
            },
            {
                "member": members[2].id,
                "amount": "200.00",
            },
        ],
    }, format="json")

    assert response.status_code == 201

    trip_id = members[0].trip_id
    response = client.get(f"/api/trips/{trip_id}/balances/")

    assert response.status_code == 200

    balances = {
        item["member"]: item["balance"]
        for item in response.data["balances"]
    }

    assert balances[members[0].id] == Decimal("500.00")
    assert balances[members[1].id] == Decimal("-300.00")
    assert balances[members[2].id] == Decimal("-200.00")

    transfers = response.data["transfers"]

    assert len(transfers) == 2

    result = {
        (item["from_member"], item["to_member"]): item["amount"]
        for item in transfers
    }

    assert result[members[1].id, members[0].id] == Decimal("300.00")
    assert result[members[2].id, members[0].id] == Decimal("200.00")
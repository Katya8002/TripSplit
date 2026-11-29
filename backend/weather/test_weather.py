from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.utils import timezone
from rest_framework.test import APIClient

from ideas.models import Idea
from schedule.models import ScheduleItem
from trips.models import Trip, TripMember

User = get_user_model()

FAKE_RESPONSE = {
    "daily": {
        "temperature_2m_max": [5.0],
        "temperature_2m_min": [-1.0],
        "precipitation_sum": [0.2],
        "weathercode": [3],
    }
}


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()


@pytest.fixture
def trip(db):
    return Trip.objects.create(
        title="Lviv", start_date="2026-12-01", end_date="2026-12-05"
    )


@pytest.fixture
def member(trip):
    user = User.objects.create_user(username="member", password="pass12345")
    TripMember.objects.create(trip=trip, user=user)
    return user


@pytest.fixture
def stranger(db):
    return User.objects.create_user(username="stranger", password="pass12345")


@pytest.fixture
def item(trip, member):
    idea = Idea.objects.create(
        trip=trip,
        author=member,
        title="Museum",
        latitude=Decimal("49.839700"),
        longitude=Decimal("24.029700"),
    )
    start = timezone.now() + timedelta(days=2)
    return ScheduleItem.objects.create(
        trip=trip,
        idea=idea,
        title="Museum",
        start=start,
        end=start + timedelta(hours=2),
    )


@pytest.fixture
def item_without_idea(trip):
    start = timezone.now() + timedelta(days=2)
    return ScheduleItem.objects.create(
        trip=trip, title="Walk", start=start, end=start + timedelta(hours=1)
    )


def client_for(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def url(trip, item):
    return f"/api/trips/{trip.id}/schedule/{item.id}/weather/"


def test_returns_forecast(trip, member, item):
    with patch("weather.services.fetch_json", return_value=FAKE_RESPONSE):
        response = client_for(member).get(url(trip, item))
    assert response.status_code == 200
    assert response.data["available"] is True
    assert response.data["temp_max"] == 5.0
    assert response.data["weather_code"] == 3


def test_response_is_cached(trip, member, item):
    with patch("weather.services.fetch_json", return_value=FAKE_RESPONSE) as mocked:
        client = client_for(member)
        client.get(url(trip, item))
        client.get(url(trip, item))
    assert mocked.call_count == 1


def test_item_without_idea_is_unavailable(trip, member, item_without_idea):
    response = client_for(member).get(url(trip, item_without_idea))
    assert response.status_code == 200
    assert response.data["available"] is False


def test_api_failure_is_unavailable(trip, member, item):
    with patch("weather.services.fetch_json", side_effect=OSError):
        response = client_for(member).get(url(trip, item))
    assert response.status_code == 200
    assert response.data["available"] is False


def test_stranger_gets_404(trip, stranger, item):
    response = client_for(stranger).get(url(trip, item))
    assert response.status_code == 404


def test_anonymous_gets_401(trip, item):
    response = APIClient().get(url(trip, item))
    assert response.status_code == 401
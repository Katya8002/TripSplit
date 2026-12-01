from datetime import UTC, datetime

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from schedule.models import ScheduleItem
from trips.models import Trip, TripMember

User = get_user_model()


@pytest.fixture
def calendar_trip(db):
    organizer = User.objects.create_user(username="organizer")
    participant = User.objects.create_user(username="participant")
    stranger = User.objects.create_user(username="stranger")

    trip = Trip.objects.create(
        title="Spain",
        start_date="2027-01-06",
        end_date="2027-01-15",
    )

    TripMember.objects.create(
        trip=trip,
        user=organizer,
        role=TripMember.Role.ORGANIZER,
    )

    TripMember.objects.create(
        trip=trip,
        user=participant,
    )

    return trip, organizer, participant, stranger


def export_url(trip):
    return f"/api/trips/{trip.id}/schedule/export/"


def test_calendar_content(calendar_trip):
    trip, organizer, _, _ = calendar_trip

    ScheduleItem.objects.create(
        trip=trip,
        title="Музей",
        location="Madrid",
        description="Tickets, tour",
        start=datetime(2027, 1, 7, 10, 0, tzinfo=UTC),
        end=datetime(2027, 1, 7, 12, 0, tzinfo=UTC),
    )

    client = APIClient()
    client.force_authenticate(user=organizer)

    response = client.get(export_url(trip))

    assert response.status_code == 200
    assert response["Content-Type"] == "text/calendar; charset=utf-8"
    assert f"trip-{trip.id}.ics" in response["Content-Disposition"]

    content = response.content.decode("utf-8")

    assert "BEGIN:VCALENDAR" in content
    assert "BEGIN:VEVENT" in content
    assert "DTSTART:20270107T100000Z" in content
    assert "DTEND:20270107T120000Z" in content
    assert "SUMMARY:Музей" in content
    assert "LOCATION:Madrid" in content
    assert "DESCRIPTION:Tickets\\, tour" in content
    assert "END:VCALENDAR" in content


def test_participant_can_export(calendar_trip):
    trip, _, participant, _ = calendar_trip

    client = APIClient()
    client.force_authenticate(user=participant)

    assert client.get(export_url(trip)).status_code == 200


def test_stranger_cannot_export(calendar_trip):
    trip, _, _, stranger = calendar_trip

    client = APIClient()
    client.force_authenticate(user=stranger)

    assert client.get(export_url(trip)).status_code == 404


def test_anonymous_cannot_export(calendar_trip):
    trip, _, _, _ = calendar_trip

    assert APIClient().get(export_url(trip)).status_code == 401


def test_empty_calendar(calendar_trip):
    trip, organizer, _, _ = calendar_trip

    client = APIClient()
    client.force_authenticate(user=organizer)

    response = client.get(export_url(trip))

    assert response.status_code == 200
    assert b"BEGIN:VCALENDAR" in response.content
    assert b"BEGIN:VEVENT" not in response.content
    assert b"END:VCALENDAR" in response.content
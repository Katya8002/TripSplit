from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from schedule.models import ScheduleItem
from trips.models import Trip

from .services import get_forecast


class ScheduleWeatherView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, trip_id, item_id):
        trips = Trip.objects.filter(members__user=request.user)
        trip = get_object_or_404(trips, pk=trip_id)
        item = get_object_or_404(ScheduleItem, pk=item_id, trip=trip)
        idea = item.idea
        if idea is None or idea.latitude is None or idea.longitude is None:
            return Response({"available": False, "reason": "no_coordinates"})
        forecast = get_forecast(idea.latitude, idea.longitude, item.start.date())
        if forecast is None:
            return Response({"available": False, "reason": "unavailable"})
        return Response({"available": True, **forecast})
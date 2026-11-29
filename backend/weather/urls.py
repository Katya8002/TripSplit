from django.urls import path

from .views import ScheduleWeatherView

urlpatterns = [
    path(
        "trips/<int:trip_id>/schedule/<int:item_id>/weather/",
        ScheduleWeatherView.as_view(),
        name="schedule-weather",
    ),
]
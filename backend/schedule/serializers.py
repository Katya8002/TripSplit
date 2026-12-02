from datetime import timedelta

from django.db.models import F
from rest_framework import serializers

from .models import ScheduleItem


class ScheduleItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleItem
        fields = ("id", "trip", "idea", "title", "description", "location", "start", "end")
        read_only_fields = ("trip",)

    def validate(self, data):
        start = data.get("start", getattr(self.instance, "start", None))
        end = data.get("end", getattr(self.instance, "end", None))

        if start and end and end < start:
            raise serializers.ValidationError(
                {"end": "Час завершення не може бути раніше за час початку"}
            )

        if start and end and end - start < timedelta(minutes=20):
            raise serializers.ValidationError(
                {"end": "Мінімальна тривалість події — 20 хвилин"}
            )

        idea = data.get("idea")
        if idea and idea.trip_id != self.context["trip"].id:
            raise serializers.ValidationError(
                {"idea": "Ця ідея належить іншій поїздці"}
            )

        if start and end and start < end:
            overlapping_items = ScheduleItem.objects.filter(
                trip=self.context["trip"],
                start__lt=end,
                end__gt=start,
            ).filter(end__gt=F("start"))

            if self.instance:
                overlapping_items = overlapping_items.exclude(
                    pk=self.instance.pk
                )

            if overlapping_items.exists():
                raise serializers.ValidationError(
                    {"start": "Ця подія перетинається з іншою подією в розкладі"}
                )

        return data
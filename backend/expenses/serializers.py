from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from trips.models import TripMember

from .models import Expense, ExpenseShare, Settlement
from .services import calculate_balances


class ExpenseShareSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseShare
        fields = ["id", "member", "amount"]


class ExpenseSerializer(serializers.ModelSerializer):
    shares = ExpenseShareSerializer(many=True, read_only=True)

    participants = serializers.PrimaryKeyRelatedField(
        queryset=TripMember.objects.all(),
        many=True,
        write_only=True,
        allow_empty=False,
    )

    class Meta:
        model = Expense
        fields = [
            "id",
            "trip",
            "title",
            "amount",
            "paid_by",
            "participants",
            "shares",
            "created_at",
        ]
        read_only_fields = ["id", "trip", "created_at"]

    def validate(self, attrs):
        trip = self.context["trip"]
        participants = attrs["participants"]

        if attrs["paid_by"].trip_id != trip.id:
            raise serializers.ValidationError(
                "Payer must be a member of this trip."
            )

        for member in participants:
            if member.trip_id != trip.id:
                raise serializers.ValidationError(
                    "All participants must belong to this trip."
                )

        if len(set(participants)) != len(participants):
            raise serializers.ValidationError(
                "Participants must not be duplicated."
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        participants = validated_data.pop("participants")

        expense = Expense.objects.create(
            trip=self.context["trip"],
            **validated_data,
        )

        cents = int(expense.amount * 100)

        share, remainder = divmod(
            cents, len(participants)
        )

        for index, member in enumerate(participants):
            amount = share

            if index < remainder:
                amount += 1

            ExpenseShare.objects.create(
                expense=expense,
                member=member,
                amount=Decimal(amount) / 100,
            )

        return expense

class SettlementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settlement
        fields = [
            "id",
            "trip",
            "from_member",
            "to_member",
            "amount",
            "created_at",
        ]

        read_only_fields = ["id", "trip", "created_at"]

    def validate(self, attrs):
        trip = self.context["trip"]
        sender = attrs["from_member"]
        receiver = attrs["to_member"]

        if sender.trip_id != trip.id:
            raise serializers.ValidationError(
                "Sender must belong to this trip."
            )

        if receiver.trip_id != trip.id:
            raise serializers.ValidationError(
                "Receiver must belong to this trip."
            )

        if sender == receiver:
            raise serializers.ValidationError(
                "Cannot send money to yourself."
            )

        if sender.user_id != self.context["request"].user.id:
            raise serializers.ValidationError(
                "You can only settle your own debts."
            )

        if attrs["amount"] <= 0:
            raise serializers.ValidationError(
                "Amount must be positive."
            )

        balances = calculate_balances(trip)

        sender_balance = Decimal("0.00")
        receiver_balance = Decimal("0.00")

        for member in balances:
            if member["member"] == sender.id:
                sender_balance = member["balance"]

            if member["member"] == receiver.id:
                receiver_balance = member["balance"]

        if sender_balance >= 0:
            raise serializers.ValidationError(
                "Sender has no debt."
            )

        if receiver_balance <= 0:
            raise serializers.ValidationError(
                "Receiver has no outstanding credit."
            )

        max_amount = min(-sender_balance, receiver_balance)

        if attrs["amount"] > max_amount:
            raise serializers.ValidationError(
                "Amount exceeds the outstanding debt."
            )
            
        return attrs

    def create(self, validated_data):
        return Settlement.objects.create(
            trip=self.context["trip"],
            **validated_data,
        )
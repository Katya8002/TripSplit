from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from trips.models import Trip

from .models import Expense
from .serializers import ExpenseSerializer, SettlementSerializer
from .services import calculate_balances, calculate_transfers


class ExpenseListCreateView(generics.ListCreateAPIView):
    serializer_class = ExpenseSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get_trip(self):
        return get_object_or_404(
            Trip,
            id=self.kwargs["trip_id"],
            members__user=self.request.user,
        )

    def get_queryset(self):
        return Expense.objects.filter(
            trip=self.get_trip()
        ).order_by("-created_at")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["trip"] = self.get_trip()
        return context

class ExpenseBalanceView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, trip_id):
        trip = get_object_or_404(
            Trip,
            id=trip_id,
            members__user=request.user,
        )

        balances = calculate_balances(trip)
        transfers = calculate_transfers(balances)

        return Response({
            "balances": balances,
            "transfers": transfers,
        })
class SettlementCreateView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, trip_id):
        trip = get_object_or_404(
            Trip.objects.select_for_update(),
            id=trip_id,
            members__user=request.user,
        )

        serializer = SettlementSerializer(
            data=request.data,
            context={
                "trip": trip,
                "request": request,
            },
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )
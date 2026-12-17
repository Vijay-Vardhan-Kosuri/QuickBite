from decimal import Decimal

from django.db.models import Avg
from rest_framework import serializers, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.orders.models import Order
from common.exceptions import BusinessRuleViolation

from .models import DeliveryPartnerRating


class DeliveryPartnerRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryPartnerRating
        fields = ["id", "order", "partner", "score", "feedback", "created_at"]
        read_only_fields = ["id", "partner", "created_at"]


class DeliveryPartnerRatingViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryPartnerRatingSerializer
    permission_classes = [IsAuthenticated]
    queryset = DeliveryPartnerRating.objects.all()

    def create(self, request, *args, **kwargs):
        order = Order.objects.filter(id=request.data.get("order"), customer=request.user).first()
        if not order or not hasattr(order, "delivery_assignment"):
            raise BusinessRuleViolation("Eligible delivered order with delivery assignment not found.")
        partner = order.delivery_assignment.partner
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rating = serializer.save(customer=request.user, partner=partner, order=order)
        avg = DeliveryPartnerRating.objects.filter(partner=partner).aggregate(avg=Avg("score"))["avg"] or 5.0
        partner.average_rating = Decimal(str(round(avg, 2)))
        partner.save(update_fields=["average_rating", "updated_at"])
        return Response(
            {"success": True, "data": DeliveryPartnerRatingSerializer(rating).data}, status=status.HTTP_201_CREATED
        )

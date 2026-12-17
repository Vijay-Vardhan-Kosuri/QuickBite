from decimal import Decimal

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.services import RBACService
from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from common.exceptions import ResourceOwnershipError
from common.responses import success_response
from common.validators import validate_coordinates

from .models import DeliveryTrackingRecord


class DeliveryTrackingRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryTrackingRecord
        fields = [
            "id",
            "order",
            "partner",
            "latitude",
            "longitude",
            "speed_kmh",
            "eta_minutes",
            "is_simulated_dev_mode",
            "created_at",
        ]


class TrackingViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DeliveryTrackingRecordSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["order"]

    def get_queryset(self):
        user = self.request.user
        qs = DeliveryTrackingRecord.objects.select_related("order", "partner").all()
        if user.is_superuser or RBACService.has_permission(user, "delivery.assign"):
            return qs
        return qs.filter(order__customer=user) | qs.filter(partner__user=user)

    @action(detail=False, methods=["post"], url_path="update-location")
    def update_location(self, request):
        order = get_object_or_404(Order, id=request.data.get("order_id"))
        partner = DeliveryPartnerProfile.objects.filter(user=request.user).first()
        if not partner:
            raise ResourceOwnershipError("Only an assigned delivery partner can publish location updates.")
        if not hasattr(order, "delivery_assignment") or order.delivery_assignment.partner_id != partner.id:
            raise ResourceOwnershipError("You are not assigned to this order.")

        lat = Decimal(str(request.data.get("latitude")))
        lng = Decimal(str(request.data.get("longitude")))
        validate_coordinates(lat, lng)
        eta_minutes = int(request.data.get("eta_minutes", 12))
        is_simulated = bool(request.data.get("is_simulated_dev_mode", False))

        record = DeliveryTrackingRecord.objects.create(
            order=order,
            partner=partner,
            latitude=lat,
            longitude=lng,
            speed_kmh=Decimal(str(request.data.get("speed_kmh", "25.0"))),
            eta_minutes=eta_minutes,
            is_simulated_dev_mode=is_simulated,
        )
        partner.current_latitude = lat
        partner.current_longitude = lng
        partner.save(update_fields=["current_latitude", "current_longitude", "updated_at"])

        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f"tracking_{order.id}",
                {
                    "type": "tracking.location_update",
                    "order_id": str(order.id),
                    "latitude": str(lat),
                    "longitude": str(lng),
                    "eta_minutes": eta_minutes,
                    "is_simulated_dev_mode": is_simulated,
                },
            )
        return Response(
            {"success": True, "data": DeliveryTrackingRecordSerializer(record).data}, status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=["get"], url_path="order/(?P<order_id>[0-9a-f-]+)")
    def order_tracking(self, request, order_id=None):
        order = get_object_or_404(Order, id=order_id)
        user = request.user
        is_allowed = (
            user.is_superuser
            or order.customer_id == user.id
            or RBACService.has_permission(user, "delivery.assign")
            or (hasattr(order, "delivery_assignment") and order.delivery_assignment.partner.user_id == user.id)
        )
        if not is_allowed:
            raise ResourceOwnershipError("You are not authorized to track this order.")
        records = DeliveryTrackingRecord.objects.filter(order=order)[:20]
        return success_response(
            {
                "order_id": str(order.id),
                "order_number": order.order_number,
                "status": order.status,
                "estimated_delivery_minutes": order.estimated_delivery_minutes,
                "latest_location": DeliveryTrackingRecordSerializer(records[0]).data if records else None,
                "history": DeliveryTrackingRecordSerializer(records, many=True).data,
            }
        )

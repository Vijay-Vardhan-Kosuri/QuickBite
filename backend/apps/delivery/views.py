from django.shortcuts import get_object_or_404
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from common.responses import success_response

from .models import DeliveryAssignment
from .services import DeliveryService


class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    restaurant_name = serializers.CharField(source="order.restaurant.name", read_only=True)
    delivery_address = serializers.JSONField(source="order.delivery_address_snapshot", read_only=True)
    delivery_instructions = serializers.CharField(source="order.delivery_instructions", read_only=True)
    partner_name = serializers.CharField(source="partner.user.full_name", read_only=True)

    class Meta:
        model = DeliveryAssignment
        fields = [
            "id",
            "order",
            "order_number",
            "restaurant_name",
            "delivery_address",
            "delivery_instructions",
            "partner",
            "partner_name",
            "status",
            "assigned_at",
            "accepted_at",
            "picked_up_at",
            "delivered_at",
            "rejection_reason",
            "delivery_otp",
        ]


class DeliveryAssignmentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DeliveryAssignmentSerializer
    filterset_fields = ["status", "partner"]

    def get_queryset(self):
        user = self.request.user
        qs = DeliveryAssignment.objects.select_related("order__restaurant", "partner__user").all()
        if user.is_superuser or RBACService.has_permission(user, "delivery.assign"):
            return qs
        return qs.filter(partner__user=user)

    def get_permissions(self):
        if self.action == "assign":
            return [IsAuthenticated(), HasRBACPermission()]
        return [IsAuthenticated()]

    required_permission = "delivery.assign"

    @action(detail=False, methods=["post"], url_path="assign")
    def assign(self, request):
        order = get_object_or_404(Order, id=request.data.get("order_id"))
        partner = get_object_or_404(DeliveryPartnerProfile, id=request.data.get("partner_id"))
        assignment = DeliveryService.assign_partner(order, partner, request.user)
        return Response(
            {"success": True, "data": DeliveryAssignmentSerializer(assignment).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="respond")
    def respond(self, request, pk=None):
        assignment = self.get_object()
        accept = bool(request.data.get("accept", True))
        reason = request.data.get("reason", "")
        updated = DeliveryService.respond(assignment, request.user, accept=accept, reason=reason)
        return success_response(DeliveryAssignmentSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="pickup")
    def pickup(self, request, pk=None):
        assignment = self.get_object()
        updated = DeliveryService.confirm_pickup(assignment, request.user)
        return success_response(DeliveryAssignmentSerializer(updated).data, message="Pickup confirmed.")

    @action(detail=True, methods=["post"], url_path="out-for-delivery")
    def out_for_delivery(self, request, pk=None):
        assignment = self.get_object()
        updated = DeliveryService.mark_out_for_delivery(assignment, request.user)
        return success_response(DeliveryAssignmentSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):
        assignment = self.get_object()
        updated = DeliveryService.complete_delivery(assignment, request.user)
        return success_response(DeliveryAssignmentSerializer(updated).data, message="Delivery completed.")

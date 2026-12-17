from django.shortcuts import get_object_or_404
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.orders.models import Order
from common.responses import success_response

from .models import Refund
from .services import RefundService


class RefundSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    requested_by_email = serializers.EmailField(source="requested_by.email", read_only=True)

    class Meta:
        model = Refund
        fields = [
            "id",
            "payment",
            "order",
            "order_number",
            "requested_by",
            "requested_by_email",
            "approved_by",
            "amount",
            "reason",
            "status",
            "gateway_refund_id",
            "admin_notes",
            "processed_at",
            "created_at",
        ]


class RefundViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RefundSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Refund.objects.select_related("order", "payment", "requested_by", "approved_by").all()
        if user.is_superuser or RBACService.has_permission(user, "payment.refund"):
            return qs
        return qs.filter(requested_by=user)

    def get_permissions(self):
        if self.action == "process":
            return [IsAuthenticated(), HasRBACPermission()]
        return [IsAuthenticated()]

    required_permission = "payment.refund"

    @action(detail=False, methods=["post"], url_path="request")
    def request_refund(self, request):
        order = get_object_or_404(Order, id=request.data.get("order_id"))
        amount = request.data.get("amount")
        reason = request.data.get("reason", "Customer requested refund")
        refund = RefundService.request_refund(order, request.user, amount=amount, reason=reason)
        return Response({"success": True, "data": RefundSerializer(refund).data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="process")
    def process(self, request, pk=None):
        refund = self.get_object()
        approve = bool(request.data.get("approve", True))
        notes = request.data.get("notes", "")
        updated = RefundService.process_refund(refund, request.user, approve=approve, notes=notes)
        return success_response(RefundSerializer(updated).data, message=f"Refund {updated.status}.")

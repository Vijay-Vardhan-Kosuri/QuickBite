import json

from django.shortcuts import get_object_or_404
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.services import RBACService
from apps.orders.models import Order
from common.exceptions import BusinessRuleViolation
from common.responses import success_response

from .models import Payment
from .services import PaymentService


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "order",
            "order_number",
            "customer",
            "amount",
            "currency",
            "payment_method",
            "status",
            "idempotency_key",
            "gateway_transaction_id",
            "masked_account",
            "failure_reason",
            "verified_at",
            "created_at",
        ]


class InitiatePaymentSerializer(serializers.Serializer):
    order_id = serializers.UUIDField()
    payment_method = serializers.ChoiceField(choices=Payment.Method.choices, default=Payment.Method.UPI)
    idempotency_key = serializers.CharField(max_length=120)
    masked_account = serializers.CharField(max_length=40, required=False, allow_blank=True, default="")


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "payment_method", "order"]

    def get_queryset(self):
        user = self.request.user
        qs = Payment.objects.select_related("order", "customer").all()
        if user.is_superuser or RBACService.has_permission(user, "payment.read"):
            if RBACService.get_accessible_restaurant_ids(user) is None:
                return qs
        return qs.filter(customer=user)

    @action(detail=False, methods=["post"], url_path="initiate")
    def initiate(self, request):
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        order = get_object_or_404(Order, id=data["order_id"])
        payment = PaymentService.initiate_payment(
            order=order,
            user=request.user,
            payment_method=data["payment_method"],
            idempotency_key=data["idempotency_key"],
            masked_account=data.get("masked_account", ""),
        )
        return Response({"success": True, "data": PaymentSerializer(payment).data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="verify")
    def verify(self, request, pk=None):
        payment = self.get_object()
        simulate_failure = bool(request.data.get("simulate_failure", False))
        failure_reason = request.data.get("failure_reason", "")
        updated = PaymentService.verify_payment(
            payment, simulate_failure=simulate_failure, failure_reason=failure_reason
        )
        return success_response(PaymentSerializer(updated).data, message=f"Payment {updated.status}.")


class PaymentWebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        signature = request.headers.get("X-QuickBite-Signature", "")
        if not PaymentService.verify_webhook_signature(request.body, signature):
            raise BusinessRuleViolation("Invalid webhook signature.")
        payload = json.loads(request.body.decode("utf-8") or "{}")
        payment = PaymentService.handle_webhook(
            gateway_transaction_id=payload.get("gateway_transaction_id", ""),
            event_status=payload.get("status", "FAILED"),
        )
        return success_response(PaymentSerializer(payment).data, message="Webhook processed.")

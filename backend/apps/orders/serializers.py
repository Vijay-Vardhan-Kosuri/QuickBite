from rest_framework import serializers

from apps.order_items.views import OrderItemSerializer

from .models import Order, OrderStatusHistory


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    updated_by_email = serializers.EmailField(source="updated_by.email", read_only=True, default=None)

    class Meta:
        model = OrderStatusHistory
        fields = ["id", "previous_status", "new_status", "updated_by_email", "reason", "metadata", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    customer_email = serializers.EmailField(source="customer.email", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "customer",
            "customer_name",
            "customer_email",
            "restaurant",
            "restaurant_name",
            "branch",
            "delivery_address_snapshot",
            "status",
            "payment_method",
            "subtotal",
            "discount_amount",
            "delivery_fee",
            "tax_amount",
            "grand_total",
            "delivery_instructions",
            "cancellation_reason",
            "estimated_delivery_minutes",
            "placed_at",
            "delivered_at",
            "created_at",
            "items",
            "status_history",
        ]


class CheckoutSerializer(serializers.Serializer):
    address_id = serializers.UUIDField()
    payment_method = serializers.ChoiceField(
        choices=["UPI", "CREDIT_CARD", "DEBIT_CARD", "NET_BANKING", "COD", "WALLET"],
        default="UPI",
    )
    delivery_instructions = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class OrderTransitionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)
    reason = serializers.CharField(required=False, allow_blank=True, default="")

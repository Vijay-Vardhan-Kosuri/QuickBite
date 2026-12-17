from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.services import RBACService

from .models import Invoice


class InvoiceSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "order",
            "order_number",
            "customer",
            "customer_name",
            "restaurant",
            "restaurant_name",
            "subtotal",
            "discount_amount",
            "delivery_fee",
            "tax_amount",
            "grand_total",
            "created_at",
        ]


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["restaurant", "order"]

    def get_queryset(self):
        user = self.request.user
        qs = Invoice.objects.select_related("order", "restaurant", "customer").all()
        if user.is_superuser or RBACService.has_permission(user, "finance.manage"):
            return qs
        return qs.filter(customer=user)

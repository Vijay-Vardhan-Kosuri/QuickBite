from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from .models import OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "id",
            "order",
            "food_item",
            "food_item_name",
            "quantity",
            "unit_price",
            "customization_price",
            "selected_options",
            "special_instructions",
            "line_total",
        ]


class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["order"]

    def get_queryset(self):
        return OrderItem.objects.select_related("order", "food_item").all()

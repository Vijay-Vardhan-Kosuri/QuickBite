from decimal import Decimal

from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.restaurants.services import RestaurantService
from common.responses import success_response

from .models import InventoryItem, InventoryTransaction
from .services import InventoryService


class InventoryItemSerializer(serializers.ModelSerializer):
    is_low_stock = serializers.BooleanField(read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = InventoryItem
        fields = [
            "id",
            "restaurant",
            "restaurant_name",
            "branch",
            "food_item",
            "ingredient_name",
            "sku",
            "unit",
            "current_stock",
            "low_stock_threshold",
            "reorder_quantity",
            "unit_cost",
            "is_active",
            "is_low_stock",
            "created_at",
        ]


class InventoryTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryTransaction
        fields = [
            "id",
            "inventory_item",
            "transaction_type",
            "quantity_delta",
            "previous_stock",
            "new_stock",
            "reference_order_id",
            "notes",
            "created_at",
        ]


class StockAdjustSerializer(serializers.Serializer):
    transaction_type = serializers.ChoiceField(choices=InventoryTransaction.TransactionType.choices)
    quantity_delta = serializers.DecimalField(max_digits=12, decimal_places=3)
    notes = serializers.CharField(required=False, allow_blank=True, default="")


class InventoryViewSet(viewsets.ModelViewSet):
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "inventory.manage"
    filterset_fields = ["restaurant", "branch", "is_active"]
    search_fields = ["ingredient_name", "sku"]

    def get_queryset(self):
        qs = InventoryItem.objects.select_related("restaurant").all()
        accessible_ids = RBACService.get_accessible_restaurant_ids(self.request.user)
        if accessible_ids is not None:
            return qs.filter(restaurant_id__in=accessible_ids)
        return qs

    def perform_create(self, serializer):
        RestaurantService.assert_restaurant_access(self.request.user, serializer.validated_data["restaurant"])
        serializer.save()

    @action(detail=True, methods=["post"], url_path="adjust")
    def adjust(self, request, pk=None):
        serializer = StockAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = InventoryService.adjust_stock(
            inventory_item_id=pk,
            transaction_type=serializer.validated_data["transaction_type"],
            quantity_delta=Decimal(serializer.validated_data["quantity_delta"]),
            actor=request.user,
            notes=serializer.validated_data.get("notes", ""),
        )
        return success_response(InventoryItemSerializer(item).data, message="Stock adjusted.")

    @action(detail=True, methods=["get"], url_path="transactions")
    def transactions(self, request, pk=None):
        item = self.get_object()
        txs = item.transactions.all()[:50]
        return success_response(InventoryTransactionSerializer(txs, many=True).data)

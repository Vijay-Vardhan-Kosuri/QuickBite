from django.shortcuts import get_object_or_404
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.restaurants.models import Restaurant
from common.responses import success_response

from .models import RestaurantSettlement
from .services import SettlementService


class RestaurantSettlementSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = RestaurantSettlement
        fields = [
            "id",
            "restaurant",
            "restaurant_name",
            "period_start",
            "period_end",
            "gross_amount",
            "commission_deducted",
            "net_payout_amount",
            "status",
            "reference_number",
            "paid_at",
            "created_at",
        ]


class SettlementViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RestaurantSettlementSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "report.read",
        "retrieve": "report.read",
        "generate": "finance.manage",
        "mark_paid": "finance.manage",
    }
    filterset_fields = ["restaurant", "status"]

    def get_queryset(self):
        qs = RestaurantSettlement.objects.select_related("restaurant").all()
        accessible_ids = RBACService.get_accessible_restaurant_ids(self.request.user)
        if accessible_ids is not None:
            return qs.filter(restaurant_id__in=accessible_ids)
        return qs

    @action(detail=False, methods=["post"], url_path="generate")
    def generate(self, request):
        restaurant = get_object_or_404(Restaurant, id=request.data.get("restaurant_id"))
        settlement = SettlementService.generate_for_restaurant(restaurant, actor=request.user)
        return Response(
            {"success": True, "data": RestaurantSettlementSerializer(settlement).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="mark-paid")
    def mark_paid(self, request, pk=None):
        settlement = self.get_object()
        updated = SettlementService.mark_paid(
            settlement, request.user, reference_number=request.data.get("reference_number", "")
        )
        return success_response(RestaurantSettlementSerializer(updated).data, message="Settlement marked paid.")

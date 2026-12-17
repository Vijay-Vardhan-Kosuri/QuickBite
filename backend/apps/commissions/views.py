from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService

from .models import Commission


class CommissionSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = Commission
        fields = [
            "id",
            "order",
            "order_number",
            "restaurant",
            "restaurant_name",
            "gross_amount",
            "commission_rate",
            "commission_amount",
            "net_restaurant_amount",
            "status",
            "created_at",
        ]


class CommissionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CommissionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "report.read"
    filterset_fields = ["restaurant", "status"]

    def get_queryset(self):
        qs = Commission.objects.select_related("order", "restaurant").all()
        accessible_ids = RBACService.get_accessible_restaurant_ids(self.request.user)
        if accessible_ids is not None:
            return qs.filter(restaurant_id__in=accessible_ids)
        return qs

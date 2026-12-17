from rest_framework import serializers, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.authorization.permissions import HasRBACPermission

from .models import Promotion


class PromotionSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True, default=None)

    class Meta:
        model = Promotion
        fields = [
            "id",
            "title",
            "description",
            "banner_url",
            "restaurant",
            "restaurant_name",
            "discount_text",
            "start_date",
            "end_date",
            "is_active",
            "impressions_count",
            "clicks_count",
            "created_at",
        ]


class PromotionViewSet(viewsets.ModelViewSet):
    queryset = Promotion.objects.select_related("restaurant").all()
    serializer_class = PromotionSerializer
    filterset_fields = ["is_active", "restaurant"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "coupon.manage"

from decimal import Decimal

from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.authorization.permissions import HasRBACPermission
from apps.restaurants.models import Restaurant
from common.responses import success_response

from .models import Coupon
from .services import CouponService


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            "id",
            "code",
            "description",
            "discount_type",
            "discount_value",
            "min_order_value",
            "max_discount_amount",
            "restaurant",
            "valid_from",
            "valid_until",
            "usage_limit",
            "used_count",
            "per_customer_limit",
            "is_first_order_only",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "used_count", "created_at"]

    def validate_code(self, value):
        return value.strip().upper()


class CouponViewSet(viewsets.ModelViewSet):
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer
    filterset_fields = ["discount_type", "is_active", "restaurant"]
    search_fields = ["code", "description"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action == "validate_coupon":
            return [IsAuthenticated()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "coupon.manage"

    @action(detail=False, methods=["post"], url_path="validate")
    def validate_coupon(self, request):
        code = request.data.get("code", "")
        restaurant_id = request.data.get("restaurant_id")
        subtotal = Decimal(str(request.data.get("subtotal", "0")))
        restaurant = Restaurant.objects.filter(id=restaurant_id).first() if restaurant_id else None
        coupon, discount = CouponService.validate_and_calculate(code, request.user, restaurant, subtotal)
        return success_response({"code": coupon.code, "discount": str(discount), "coupon_id": str(coupon.id)})

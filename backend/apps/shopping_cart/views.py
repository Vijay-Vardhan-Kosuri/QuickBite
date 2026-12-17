from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.responses import success_response

from .services import CartService


class AddCartItemSerializer(serializers.Serializer):
    food_item_id = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=50, default=1)
    selected_option_ids = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)
    special_instructions = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    clear_if_different_restaurant = serializers.BooleanField(default=False)


class UpdateCartItemSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=0, max_value=50)


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return success_response(CartService.get_summary(request.user))

    def delete(self, request):
        CartService.clear_cart(request.user)
        return success_response(CartService.get_summary(request.user), message="Cart cleared.")


class CartAddItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        CartService.add_item(user=request.user, **serializer.validated_data)
        return Response(
            {"success": True, "message": "Item added to cart.", "data": CartService.get_summary(request.user)},
            status=status.HTTP_201_CREATED,
        )


class CartItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        CartService.update_item_quantity(request.user, item_id, serializer.validated_data["quantity"])
        return success_response(CartService.get_summary(request.user), message="Cart updated.")

    def delete(self, request, item_id):
        CartService.update_item_quantity(request.user, item_id, 0)
        return success_response(CartService.get_summary(request.user), message="Item removed from cart.")


class CartApplyCouponView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get("code", "")
        summary = CartService.apply_coupon(request.user, code)
        return success_response(summary, message="Coupon applied.")

    def delete(self, request):
        summary = CartService.remove_coupon(request.user)
        return success_response(summary, message="Coupon removed.")

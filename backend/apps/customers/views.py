"""Customer API views for addresses, profile, and favorites."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.responses import success_response

from .models import CustomerAddress, FavoriteFoodItem, FavoriteRestaurant
from .serializers import (
    CustomerAddressSerializer,
    CustomerProfileSerializer,
    FavoriteFoodItemSerializer,
    FavoriteRestaurantSerializer,
)
from .services import CustomerService


class CustomerAddressViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerAddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CustomerAddress.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        address = CustomerService.create_address(request.user, serializer.validated_data)
        return Response(
            {"success": True, "data": CustomerAddressSerializer(address).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="set-default")
    def set_default(self, request, pk=None):
        address = CustomerService.set_default_address(request.user, pk)
        return success_response(CustomerAddressSerializer(address).data, message="Default address updated.")


class CustomerProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = CustomerService.get_or_create_profile(request.user)
        return success_response(CustomerProfileSerializer(profile).data)

    def patch(self, request):
        profile = CustomerService.get_or_create_profile(request.user)
        serializer = CustomerProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(serializer.data, message="Customer preferences updated.")


class FavoriteViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"], url_path="restaurants")
    def list_restaurants(self, request):
        favs = FavoriteRestaurant.objects.select_related("restaurant").filter(user=request.user)
        return success_response(FavoriteRestaurantSerializer(favs, many=True).data)

    @action(detail=False, methods=["post"], url_path="restaurants/toggle")
    def toggle_restaurant(self, request):
        restaurant_id = request.data.get("restaurant_id")
        added, _ = CustomerService.toggle_favorite_restaurant(request.user, restaurant_id)
        return success_response({"favorited": added})

    @action(detail=False, methods=["get"], url_path="food-items")
    def list_food_items(self, request):
        favs = FavoriteFoodItem.objects.select_related("food_item").filter(user=request.user)
        return success_response(FavoriteFoodItemSerializer(favs, many=True).data)

    @action(detail=False, methods=["post"], url_path="food-items/toggle")
    def toggle_food_item(self, request):
        food_item_id = request.data.get("food_item_id")
        added, _ = CustomerService.toggle_favorite_food_item(request.user, food_item_id)
        return success_response({"favorited": added})

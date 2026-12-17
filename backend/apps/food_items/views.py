"""Serializers, views, and URLs for food items."""

from django.utils.text import slugify
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.food_customization.serializers import CustomizationGroupSerializer
from apps.restaurants.services import RestaurantService
from common.responses import success_response

from .models import FoodImage, FoodItem


class FoodImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodImage
        fields = ["id", "image_url", "alt_text", "is_primary"]


class FoodItemSerializer(serializers.ModelSerializer):
    effective_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    customization_groups = CustomizationGroupSerializer(many=True, read_only=True)
    images = FoodImageSerializer(many=True, read_only=True)

    class Meta:
        model = FoodItem
        fields = [
            "id",
            "restaurant",
            "restaurant_name",
            "category",
            "category_name",
            "name",
            "slug",
            "description",
            "price",
            "discounted_price",
            "effective_price",
            "dietary_type",
            "spice_level",
            "prep_time_minutes",
            "calories",
            "is_available",
            "is_featured",
            "image_url",
            "customization_groups",
            "images",
            "created_at",
        ]
        read_only_fields = ["id", "slug", "created_at"]


class FoodItemViewSet(viewsets.ModelViewSet):
    serializer_class = FoodItemSerializer
    filterset_fields = ["restaurant", "category", "dietary_type", "is_available", "is_featured", "spice_level"]
    search_fields = ["name", "description", "category__name", "restaurant__name"]
    ordering_fields = ["price", "prep_time_minutes", "created_at", "name"]

    def get_queryset(self):
        return (
            FoodItem.objects.select_related("restaurant", "category")
            .prefetch_related("customization_groups__options", "images")
            .all()
        )

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "food_item.manage"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        restaurant = serializer.validated_data["restaurant"]
        RestaurantService.assert_restaurant_access(request.user, restaurant)

        base_slug = slugify(serializer.validated_data["name"])
        slug = base_slug
        counter = 1
        while FoodItem.all_objects.filter(restaurant=restaurant, slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        item = serializer.save(slug=slug)
        return Response({"success": True, "data": FoodItemSerializer(item).data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        item = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, item.restaurant)
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=["post"], url_path="toggle-availability")
    def toggle_availability(self, request, pk=None):
        item = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, item.restaurant)
        item.is_available = not item.is_available
        item.save(update_fields=["is_available", "updated_at"])
        return success_response(FoodItemSerializer(item).data, message="Food item availability updated.")

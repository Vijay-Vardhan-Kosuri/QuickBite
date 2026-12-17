from rest_framework import serializers, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.restaurants.services import RestaurantService

from .models import FoodCategory


class FoodCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodCategory
        fields = ["id", "restaurant", "menu", "name", "description", "display_order", "is_active", "created_at"]


class FoodCategoryViewSet(viewsets.ModelViewSet):
    queryset = FoodCategory.objects.select_related("restaurant", "menu").all()
    serializer_class = FoodCategorySerializer
    filterset_fields = ["restaurant", "menu", "is_active"]
    search_fields = ["name", "description"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "menu.manage"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        RestaurantService.assert_restaurant_access(request.user, serializer.validated_data["restaurant"])
        cat = serializer.save()
        return Response({"success": True, "data": FoodCategorySerializer(cat).data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        cat = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, cat.restaurant)
        return super().update(request, *args, **kwargs)

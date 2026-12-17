from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.authorization.permissions import HasRBACPermission
from apps.restaurants.services import RestaurantService

from .models import CustomizationGroup, CustomizationOption
from .serializers import CustomizationGroupSerializer, CustomizationOptionSerializer


class CustomizationGroupViewSet(viewsets.ModelViewSet):
    queryset = CustomizationGroup.objects.select_related("food_item__restaurant").prefetch_related("options").all()
    serializer_class = CustomizationGroupSerializer
    filterset_fields = ["food_item"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "food_item.manage"

    def perform_create(self, serializer):
        RestaurantService.assert_restaurant_access(self.request.user, serializer.validated_data["food_item"].restaurant)
        serializer.save()


class CustomizationOptionViewSet(viewsets.ModelViewSet):
    queryset = CustomizationOption.objects.select_related("group__food_item__restaurant").all()
    serializer_class = CustomizationOptionSerializer
    filterset_fields = ["group", "is_available"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "food_item.manage"

    def perform_create(self, serializer):
        RestaurantService.assert_restaurant_access(
            self.request.user, serializer.validated_data["group"].food_item.restaurant
        )
        serializer.save()

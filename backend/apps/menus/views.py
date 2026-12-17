from rest_framework import serializers, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.restaurants.services import RestaurantService

from .models import Menu


class MenuSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = Menu
        fields = [
            "id",
            "restaurant",
            "restaurant_name",
            "branch",
            "name",
            "description",
            "is_active",
            "available_from",
            "available_until",
            "display_order",
            "created_at",
        ]


class MenuViewSet(viewsets.ModelViewSet):
    serializer_class = MenuSerializer
    filterset_fields = ["restaurant", "branch", "is_active"]
    search_fields = ["name", "description"]

    def get_queryset(self):
        qs = Menu.objects.select_related("restaurant").all()
        if self.request.user.is_authenticated and self.action not in ("list", "retrieve"):
            accessible_ids = RBACService.get_accessible_restaurant_ids(self.request.user)
            if accessible_ids is not None:
                return qs.filter(restaurant_id__in=accessible_ids)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "menu.manage"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        RestaurantService.assert_restaurant_access(request.user, serializer.validated_data["restaurant"])
        menu = serializer.save()
        return Response({"success": True, "data": MenuSerializer(menu).data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        menu = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, menu.restaurant)
        return super().update(request, *args, **kwargs)

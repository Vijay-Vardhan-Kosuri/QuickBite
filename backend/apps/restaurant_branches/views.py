"""Serializers, views, and URLs for restaurant branches."""

from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.restaurants.services import RestaurantService
from common.responses import success_response

from .models import BranchBusinessHour, RestaurantBranch


class BranchBusinessHourSerializer(serializers.ModelSerializer):
    class Meta:
        model = BranchBusinessHour
        fields = ["id", "day_of_week", "open_time", "close_time", "is_closed"]


class RestaurantBranchSerializer(serializers.ModelSerializer):
    business_hours = BranchBusinessHourSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = RestaurantBranch
        fields = [
            "id",
            "restaurant",
            "restaurant_name",
            "name",
            "code",
            "phone",
            "email",
            "street_address",
            "city",
            "state",
            "postal_code",
            "latitude",
            "longitude",
            "is_primary",
            "is_open",
            "is_temporarily_closed",
            "temporary_closure_reason",
            "delivery_radius_km",
            "business_hours",
            "created_at",
        ]


class RestaurantBranchViewSet(viewsets.ModelViewSet):
    serializer_class = RestaurantBranchSerializer
    filterset_fields = ["restaurant", "city", "is_open", "is_temporarily_closed"]
    search_fields = ["name", "city", "street_address"]

    def get_queryset(self):
        qs = RestaurantBranch.objects.select_related("restaurant").prefetch_related("business_hours").all()
        if self.request.user.is_authenticated:
            accessible_ids = RBACService.get_accessible_restaurant_ids(self.request.user)
            if accessible_ids is not None and self.action not in ("list", "retrieve"):
                return qs.filter(restaurant_id__in=accessible_ids)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    permission_map = {
        "create": "restaurant.update",
        "update": "restaurant.update",
        "partial_update": "restaurant.update",
        "destroy": "restaurant.update",
        "toggle_closure": "restaurant.update",
    }

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        restaurant = serializer.validated_data["restaurant"]
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        branch = serializer.save()
        return Response(
            {"success": True, "data": RestaurantBranchSerializer(branch).data}, status=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        branch = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, branch.restaurant)
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=["post"], url_path="toggle-closure")
    def toggle_closure(self, request, pk=None):
        branch = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, branch.restaurant)
        branch.is_temporarily_closed = not branch.is_temporarily_closed
        branch.temporary_closure_reason = request.data.get("reason", "")
        branch.is_open = not branch.is_temporarily_closed
        branch.save(update_fields=["is_temporarily_closed", "temporary_closure_reason", "is_open", "updated_at"])
        return success_response(RestaurantBranchSerializer(branch).data)

"""Views for restaurant discovery, onboarding, verification, and staff."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from common.responses import success_response

from .models import Restaurant, RestaurantDocument, RestaurantEmployee
from .serializers import (
    AddRestaurantEmployeeSerializer,
    RestaurantDocumentSerializer,
    RestaurantEmployeeSerializer,
    RestaurantSerializer,
)
from .services import RestaurantService


class RestaurantViewSet(viewsets.ModelViewSet):
    serializer_class = RestaurantSerializer
    filterset_fields = ["cuisine_type", "price_tier", "is_veg_only", "verification_status", "is_accepting_orders"]
    search_fields = ["name", "cuisine_type", "description"]
    ordering_fields = ["average_rating", "avg_prep_time_minutes", "min_order_amount", "created_at"]

    def get_queryset(self):
        qs = Restaurant.objects.select_related("owner").all()
        user = self.request.user
        if self.action in ("list", "retrieve") and (
            not user.is_authenticated or RBACService.has_role(user, "customer")
        ):
            return qs.filter(verification_status=Restaurant.VerificationStatus.VERIFIED, is_active=True)

        if user.is_authenticated:
            accessible_ids = RBACService.get_accessible_restaurant_ids(user)
            if accessible_ids is not None and self.action not in ("list", "retrieve"):
                return qs.filter(id__in=accessible_ids)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    permission_map = {
        "create": "restaurant.create",
        "update": "restaurant.update",
        "partial_update": "restaurant.update",
        "destroy": "restaurant.delete",
        "verify": "restaurant.verify",
        "toggle_orders": "restaurant.update",
        "employees": "staff.manage",
        "add_employee": "staff.manage",
        "documents": "restaurant.update",
    }

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        restaurant = RestaurantService.create_restaurant(request.user, serializer.validated_data)
        return Response(
            {"success": True, "data": RestaurantSerializer(restaurant).data}, status=status.HTTP_201_CREATED
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        return success_response(RestaurantSerializer(instance).data)

    def update(self, request, *args, **kwargs):
        restaurant = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        restaurant = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        restaurant = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        restaurant.delete()
        return success_response(message="Restaurant deleted.")

    @action(detail=True, methods=["post"], url_path="verify")
    def verify(self, request, pk=None):
        restaurant = self.get_object()
        new_status = request.data.get("status", Restaurant.VerificationStatus.VERIFIED)
        notes = request.data.get("notes", "")
        updated = RestaurantService.verify_restaurant(request.user, restaurant, new_status, notes)
        return success_response(RestaurantSerializer(updated).data, message="Restaurant verification updated.")

    @action(detail=True, methods=["post"], url_path="toggle-orders")
    def toggle_orders(self, request, pk=None):
        restaurant = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        restaurant.is_accepting_orders = not restaurant.is_accepting_orders
        restaurant.save(update_fields=["is_accepting_orders", "updated_at"])
        return success_response(RestaurantSerializer(restaurant).data)

    @action(detail=True, methods=["get"], url_path="employees")
    def employees(self, request, pk=None):
        restaurant = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        emps = RestaurantEmployee.objects.select_related("user", "branch").filter(restaurant=restaurant)
        return success_response(RestaurantEmployeeSerializer(emps, many=True).data)

    @action(detail=True, methods=["post"], url_path="employees/add")
    def add_employee(self, request, pk=None):
        restaurant = self.get_object()
        serializer = AddRestaurantEmployeeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        emp = RestaurantService.add_employee(
            actor=request.user,
            restaurant=restaurant,
            email=data["email"],
            full_name=data["full_name"],
            role_slug=data["role_slug"],
            password=data.get("password", "QuickBite@123"),
            title=data.get("title", ""),
        )
        return Response(
            {"success": True, "data": RestaurantEmployeeSerializer(emp).data}, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["get", "post"], url_path="documents")
    def documents(self, request, pk=None):
        restaurant = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, restaurant)
        if request.method == "GET":
            docs = RestaurantDocument.objects.filter(restaurant=restaurant)
            return success_response(RestaurantDocumentSerializer(docs, many=True).data)
        serializer = RestaurantDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        doc = serializer.save(restaurant=restaurant)
        return Response(
            {"success": True, "data": RestaurantDocumentSerializer(doc).data}, status=status.HTTP_201_CREATED
        )

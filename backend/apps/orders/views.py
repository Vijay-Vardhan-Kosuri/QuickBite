from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.restaurants.services import RestaurantService
from common.responses import success_response

from .models import Order
from .serializers import CheckoutSerializer, OrderSerializer, OrderTransitionSerializer
from .services import OrderService, OrderStateMachine


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    filterset_fields = ["status", "restaurant", "payment_method"]
    search_fields = ["order_number", "restaurant__name", "customer__email"]
    ordering_fields = ["created_at", "grand_total"]

    def get_queryset(self):
        user = self.request.user
        qs = Order.objects.select_related("customer", "restaurant", "branch").prefetch_related(
            "items", "status_history__updated_by"
        )
        if user.is_superuser:
            return qs
        accessible_ids = RBACService.get_accessible_restaurant_ids(user)
        if accessible_ids is None:
            return qs
        if accessible_ids:
            return qs.filter(restaurant_id__in=accessible_ids)
        return qs.filter(customer=user)

    def get_permissions(self):
        if self.action in ("checkout", "cancel", "reorder", "list", "retrieve"):
            return [IsAuthenticated()]
        return [IsAuthenticated(), HasRBACPermission()]

    permission_map = {
        "transition": "order.update",
        "accept": "order.update",
        "reject": "order.update",
    }

    @action(detail=False, methods=["post"], url_path="checkout")
    def checkout(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = OrderService.place_order_from_cart(user=request.user, **serializer.validated_data)
        return Response(
            {"success": True, "message": "Order created.", "data": OrderSerializer(order).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="transition")
    def transition(self, request, pk=None):
        order = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, order.restaurant)
        serializer = OrderTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = OrderStateMachine.transition(
            order=order,
            new_status=serializer.validated_data["status"],
            actor=request.user,
            reason=serializer.validated_data.get("reason", ""),
        )
        return success_response(OrderSerializer(updated).data, message="Order status updated.")

    @action(detail=True, methods=["post"], url_path="accept")
    def accept(self, request, pk=None):
        order = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, order.restaurant)
        updated = OrderStateMachine.transition(
            order=order,
            new_status=Order.Status.ACCEPTED,
            actor=request.user,
            reason="Accepted by restaurant",
        )
        return success_response(OrderSerializer(updated).data, message="Order accepted and sent to kitchen.")

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        order = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, order.restaurant)
        reason = request.data.get("reason", "Rejected by restaurant")
        updated = OrderStateMachine.transition(
            order=order,
            new_status=Order.Status.REJECTED,
            actor=request.user,
            reason=reason,
        )
        return success_response(OrderSerializer(updated).data, message="Order rejected.")

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        order = self.get_object()
        reason = request.data.get("reason", "Cancelled by customer")
        updated = OrderService.cancel_order(order, request.user, reason=reason)
        return success_response(OrderSerializer(updated).data, message="Order cancelled.")

    @action(detail=True, methods=["post"], url_path="reorder")
    def reorder(self, request, pk=None):
        summary = OrderService.reorder(request.user, pk)
        return success_response(summary, message="Items added to cart.")

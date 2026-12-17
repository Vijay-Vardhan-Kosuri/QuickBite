from django.shortcuts import get_object_or_404
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.accounts.models import User
from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.restaurants.services import RestaurantService
from common.responses import success_response

from .models import KitchenPrepTask, KitchenTicket
from .services import KitchenService


class KitchenPrepTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = KitchenPrepTask
        fields = ["id", "ticket", "order_item", "food_item_name", "quantity", "status", "assigned_to"]


class KitchenTicketSerializer(serializers.ModelSerializer):
    tasks = KitchenPrepTaskSerializer(many=True, read_only=True)
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.full_name", read_only=True, default=None)

    class Meta:
        model = KitchenTicket
        fields = [
            "id",
            "order",
            "order_number",
            "restaurant",
            "branch",
            "ticket_number",
            "priority",
            "status",
            "assigned_to",
            "assigned_to_name",
            "estimated_prep_minutes",
            "started_at",
            "completed_at",
            "notes",
            "tasks",
            "created_at",
        ]


class KitchenTicketViewSet(viewsets.ModelViewSet):
    serializer_class = KitchenTicketSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    permission_map = {
        "list": "kitchen.view",
        "retrieve": "kitchen.view",
        "start_prep": "kitchen.view",
        "mark_ready": "kitchen.view",
        "complete_task": "kitchen.view",
        "assign": "kitchen.manage",
        "update_priority": "kitchen.manage",
    }
    filterset_fields = ["restaurant", "status", "priority"]

    def get_queryset(self):
        qs = KitchenTicket.objects.select_related("order", "restaurant", "assigned_to").prefetch_related("tasks")
        accessible_ids = RBACService.get_accessible_restaurant_ids(self.request.user)
        if accessible_ids is not None:
            return qs.filter(restaurant_id__in=accessible_ids)
        return qs

    @action(detail=True, methods=["post"], url_path="start")
    def start_prep(self, request, pk=None):
        ticket = self.get_object()
        updated = KitchenService.start_preparation(ticket, request.user)
        return success_response(KitchenTicketSerializer(updated).data, message="Preparation started.")

    @action(detail=True, methods=["post"], url_path="ready")
    def mark_ready(self, request, pk=None):
        ticket = self.get_object()
        updated = KitchenService.mark_ready(ticket, request.user)
        return success_response(KitchenTicketSerializer(updated).data, message="Order marked ready for pickup.")

    @action(detail=True, methods=["post"], url_path="assign")
    def assign(self, request, pk=None):
        ticket = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, ticket.restaurant)
        staff = get_object_or_404(User, id=request.data.get("staff_id"))
        ticket.assigned_to = staff
        ticket.save(update_fields=["assigned_to", "updated_at"])
        return success_response(KitchenTicketSerializer(ticket).data, message="Kitchen ticket assigned.")

    @action(detail=True, methods=["post"], url_path="priority")
    def update_priority(self, request, pk=None):
        ticket = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, ticket.restaurant)
        ticket.priority = request.data.get("priority", KitchenTicket.Priority.HIGH)
        ticket.save(update_fields=["priority", "updated_at"])
        return success_response(KitchenTicketSerializer(ticket).data)

    @action(detail=False, methods=["post"], url_path="tasks/(?P<task_id>[0-9a-f-]+)/complete")
    def complete_task(self, request, task_id=None):
        task = get_object_or_404(KitchenPrepTask.objects.select_related("ticket__restaurant"), id=task_id)
        updated = KitchenService.complete_task(task, request.user)
        return success_response(KitchenPrepTaskSerializer(updated).data, message="Prep task completed.")

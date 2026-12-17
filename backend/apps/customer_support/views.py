import secrets

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import User
from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.notifications.services import NotificationService
from common.responses import success_response

from .models import SupportTicket, TicketNote


class TicketNoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.full_name", read_only=True)

    class Meta:
        model = TicketNote
        fields = ["id", "ticket", "author", "author_name", "content", "is_internal", "created_at"]
        read_only_fields = ["id", "ticket", "author", "created_at"]


class SupportTicketSerializer(serializers.ModelSerializer):
    notes = TicketNoteSerializer(many=True, read_only=True)
    customer_email = serializers.EmailField(source="customer.email", read_only=True)
    agent_email = serializers.EmailField(source="assigned_agent.email", read_only=True, default=None)

    class Meta:
        model = SupportTicket
        fields = [
            "id",
            "ticket_number",
            "customer",
            "customer_email",
            "order",
            "assigned_agent",
            "agent_email",
            "subject",
            "description",
            "status",
            "priority",
            "resolution_summary",
            "resolved_at",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "ticket_number", "customer", "resolved_at", "created_at"]


class SupportTicketViewSet(viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    filterset_fields = ["status", "priority", "assigned_agent"]
    search_fields = ["ticket_number", "subject", "customer__email"]

    def get_queryset(self):
        user = self.request.user
        qs = SupportTicket.objects.select_related("customer", "assigned_agent", "order").prefetch_related(
            "notes__author"
        )
        if user.is_superuser or RBACService.has_permission(user, "support.manage"):
            return qs
        return qs.filter(customer=user)

    def get_permissions(self):
        if self.action in ("create", "list", "retrieve", "add_note"):
            return [IsAuthenticated()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "support.manage"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save(
            customer=request.user,
            ticket_number=f"TKT-{timezone.now().strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}",
        )
        return Response({"success": True, "data": SupportTicketSerializer(ticket).data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="assign")
    def assign(self, request, pk=None):
        ticket = self.get_object()
        agent = get_object_or_404(User, id=request.data.get("agent_id", request.user.id))
        ticket.assigned_agent = agent
        ticket.status = SupportTicket.Status.IN_PROGRESS
        ticket.save(update_fields=["assigned_agent", "status", "updated_at"])
        return success_response(SupportTicketSerializer(ticket).data, message="Ticket assigned.")

    @action(detail=True, methods=["post"], url_path="resolve")
    def resolve(self, request, pk=None):
        ticket = self.get_object()
        ticket.status = SupportTicket.Status.RESOLVED
        ticket.resolution_summary = request.data.get("resolution_summary", "Resolved by support.")
        ticket.resolved_at = timezone.now()
        ticket.save()
        NotificationService.create_notification(
            ticket.customer,
            f"Support Ticket {ticket.ticket_number} Resolved",
            ticket.resolution_summary,
            category="SUPPORT",
        )
        return success_response(SupportTicketSerializer(ticket).data, message="Ticket resolved.")

    @action(detail=True, methods=["post"], url_path="escalate")
    def escalate(self, request, pk=None):
        ticket = self.get_object()
        ticket.status = SupportTicket.Status.ESCALATED
        ticket.priority = SupportTicket.Priority.URGENT
        ticket.save(update_fields=["status", "priority", "updated_at"])
        return success_response(SupportTicketSerializer(ticket).data, message="Ticket escalated.")

    @action(detail=True, methods=["post"], url_path="notes")
    def add_note(self, request, pk=None):
        ticket = self.get_object()
        is_internal = bool(request.data.get("is_internal", False)) and RBACService.has_permission(
            request.user, "support.manage"
        )
        note = TicketNote.objects.create(
            ticket=ticket,
            author=request.user,
            content=request.data.get("content", ""),
            is_internal=is_internal,
        )
        return Response({"success": True, "data": TicketNoteSerializer(note).data}, status=status.HTTP_201_CREATED)

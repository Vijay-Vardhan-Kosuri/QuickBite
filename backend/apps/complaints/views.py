import secrets

from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.customer_support.models import SupportTicket
from apps.notifications.services import NotificationService
from common.responses import success_response

from .models import Complaint


class ComplaintSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    customer_email = serializers.EmailField(source="customer.email", read_only=True)

    class Meta:
        model = Complaint
        fields = [
            "id",
            "customer",
            "customer_email",
            "order",
            "order_number",
            "support_ticket",
            "category",
            "description",
            "status",
            "resolution_notes",
            "handled_by",
            "created_at",
        ]
        read_only_fields = ["id", "customer", "support_ticket", "status", "handled_by", "created_at"]


class ComplaintViewSet(viewsets.ModelViewSet):
    serializer_class = ComplaintSerializer
    filterset_fields = ["category", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Complaint.objects.select_related("customer", "order", "support_ticket").all()
        if user.is_superuser or RBACService.has_permission(user, "support.manage"):
            return qs
        return qs.filter(customer=user)

    def get_permissions(self):
        if self.action in ("create", "list", "retrieve"):
            return [IsAuthenticated()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "support.manage"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        complaint = serializer.save(customer=request.user)
        ticket = SupportTicket.objects.create(
            ticket_number=f"TKT-{timezone.now().strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}",
            customer=request.user,
            order=complaint.order,
            subject=f"Complaint: {complaint.category} ({complaint.order.order_number})",
            description=complaint.description,
            priority=SupportTicket.Priority.HIGH,
        )
        complaint.support_ticket = ticket
        complaint.save(update_fields=["support_ticket", "updated_at"])
        return Response({"success": True, "data": ComplaintSerializer(complaint).data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="update-status")
    def update_status(self, request, pk=None):
        complaint = self.get_object()
        complaint.status = request.data.get("status", Complaint.Status.INVESTIGATING)
        complaint.resolution_notes = request.data.get("resolution_notes", complaint.resolution_notes)
        complaint.handled_by = request.user
        complaint.save()
        if complaint.support_ticket and complaint.status == Complaint.Status.RESOLVED:
            complaint.support_ticket.status = SupportTicket.Status.RESOLVED
            complaint.support_ticket.resolution_summary = complaint.resolution_notes
            complaint.support_ticket.resolved_at = timezone.now()
            complaint.support_ticket.save()
        NotificationService.create_notification(
            complaint.customer,
            f"Complaint Update ({complaint.order.order_number})",
            f"Your complaint status is now {complaint.status}.",
            category="SUPPORT",
        )
        return success_response(ComplaintSerializer(complaint).data)

"""Serializers, views, and URLs for audit logs."""

from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasRBACPermission

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor_email",
            "action",
            "resource_type",
            "resource_id",
            "description",
            "ip_address",
            "metadata",
            "created_at",
        ]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "audit.read"
    filterset_fields = ["action", "resource_type"]
    search_fields = ["resource_id", "description", "actor__email"]

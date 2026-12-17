"""Platform-wide immutable audit log model."""

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    """Records security, financial, order, and administrative events."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=100, db_index=True)
    resource_type = models.CharField(max_length=80, db_index=True)
    resource_id = models.CharField(max_length=80, db_index=True)
    description = models.TextField(blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "qb_audit_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["resource_type", "resource_id"]),
            models.Index(fields=["action", "created_at"]),
        ]

    @classmethod
    def record(
        cls,
        actor,
        action: str,
        resource_type: str,
        resource_id,
        description: str = "",
        metadata: dict | None = None,
        ip_address=None,
    ):
        return cls.objects.create(
            actor=actor if actor and getattr(actor, "is_authenticated", False) else None,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            description=description,
            metadata=metadata or {},
            ip_address=ip_address,
        )

"""Database-driven RBAC models: Roles, Permissions, Mappings, and Audit History."""

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class Role(TimeStampedModel):
    """Platform or scoped role definition."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    hierarchy_level = models.PositiveIntegerField(
        default=50,
        help_text="Lower value indicates higher authority. Super Admin = 0.",
    )
    is_system_role = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "qb_roles"
        ordering = ["hierarchy_level", "name"]

    def __str__(self):
        return f"{self.name} ({self.slug})"


class Permission(TimeStampedModel):
    """Granular permission codename (e.g. restaurant.create, order.update)."""

    codename = models.CharField(max_length=120, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=80, db_index=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "qb_permissions"
        ordering = ["module", "codename"]

    def __str__(self):
        return self.codename


class RolePermission(TimeStampedModel):
    """Mapping between Role and Permission."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="role_permissions")
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_role_permissions",
    )

    class Meta:
        db_table = "qb_role_permissions"
        unique_together = [("role", "permission")]

    def __str__(self):
        return f"{self.role.slug} -> {self.permission.codename}"


class UserRole(TimeStampedModel):
    """User-to-Role assignment with optional restaurant/branch scoping."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")
    restaurant_id = models.UUIDField(null=True, blank=True, db_index=True)
    branch_id = models.UUIDField(null=True, blank=True, db_index=True)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="role_assignments_made",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "qb_user_roles"
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["user", "restaurant_id", "branch_id"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role", "restaurant_id", "branch_id"],
                name="uq_user_role_scope",
            )
        ]

    def __str__(self):
        return f"{self.user.email} : {self.role.slug}"


class PermissionAuditLog(TimeStampedModel):
    """Immutable audit log of RBAC role and permission changes."""

    class Action(models.TextChoices):
        ROLE_CREATED = "ROLE_CREATED", "Role Created"
        ROLE_UPDATED = "ROLE_UPDATED", "Role Updated"
        ROLE_ASSIGNED = "ROLE_ASSIGNED", "Role Assigned"
        ROLE_REVOKED = "ROLE_REVOKED", "Role Revoked"
        PERMISSION_GRANTED = "PERMISSION_GRANTED", "Permission Granted"
        PERMISSION_REVOKED = "PERMISSION_REVOKED", "Permission Revoked"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="rbac_audit_actions",
    )
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="rbac_audit_targets",
    )
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)
    permission = models.ForeignKey(Permission, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=40, choices=Action.choices, db_index=True)
    reason = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "qb_permission_audit_logs"
        ordering = ["-created_at"]

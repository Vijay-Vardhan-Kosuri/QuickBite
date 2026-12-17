"""Serializers for RBAC roles, permissions, assignments, and audit logs."""

from rest_framework import serializers

from .models import Permission, PermissionAuditLog, Role, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "codename", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "hierarchy_level",
            "is_system_role",
            "is_active",
            "permissions",
            "created_at",
        ]

    def get_permissions(self, obj):
        return list(obj.role_permissions.select_related("permission").values_list("permission__codename", flat=True))


class RoleCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    slug = serializers.SlugField(max_length=100)
    hierarchy_level = serializers.IntegerField(min_value=1, max_value=100, default=50)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    permissions = serializers.ListField(child=serializers.CharField(), required=False, default=list)


class RolePermissionAssignSerializer(serializers.Serializer):
    permissions = serializers.ListField(child=serializers.CharField())


class UserRoleAssignSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()
    role_id = serializers.UUIDField()
    restaurant_id = serializers.UUIDField(required=False, allow_null=True)
    branch_id = serializers.UUIDField(required=False, allow_null=True)
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class UserRoleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source="role.name", read_only=True)
    role_slug = serializers.CharField(source="role.slug", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_name",
            "role_slug",
            "restaurant_id",
            "branch_id",
            "is_active",
            "created_at",
        ]


class PermissionAuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, default=None)
    target_email = serializers.EmailField(source="target_user.email", read_only=True, default=None)
    role_slug = serializers.CharField(source="role.slug", read_only=True, default=None)

    class Meta:
        model = PermissionAuditLog
        fields = ["id", "actor_email", "target_email", "role_slug", "action", "reason", "metadata", "created_at"]

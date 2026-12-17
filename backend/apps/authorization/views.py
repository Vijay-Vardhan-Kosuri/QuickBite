"""Views for RBAC management (roles, permissions, user-role assignments, audit)."""

from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import User
from common.responses import success_response

from .models import Permission, PermissionAuditLog, Role, UserRole
from .permissions import HasRBACPermission
from .serializers import (
    PermissionAuditLogSerializer,
    PermissionSerializer,
    RoleCreateSerializer,
    RolePermissionAssignSerializer,
    RoleSerializer,
    UserRoleAssignSerializer,
    UserRoleSerializer,
)
from .services import RBACService


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("role_permissions__permission").all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"
    search_fields = ["name", "slug"]

    def create(self, request, *args, **kwargs):
        serializer = RoleCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        role = RBACService.create_role(
            actor=request.user,
            name=data["name"],
            slug=data["slug"],
            hierarchy_level=data["hierarchy_level"],
            description=data.get("description", ""),
        )
        if data.get("permissions"):
            RBACService.set_role_permissions(request.user, role, data["permissions"])
        return Response({"success": True, "data": RoleSerializer(role).data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="permissions")
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        serializer = RolePermissionAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = RBACService.set_role_permissions(request.user, role, serializer.validated_data["permissions"])
        return success_response(RoleSerializer(updated).data, message="Permissions updated.")


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"
    filterset_fields = ["module"]
    search_fields = ["codename", "name"]


class UserRoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = UserRole.objects.select_related("user", "role").all()
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "rbac.manage"
    filterset_fields = ["user", "role", "is_active"]

    @action(detail=False, methods=["post"], url_path="assign")
    def assign(self, request):
        serializer = UserRoleAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        target_user = get_object_or_404(User, id=data["user_id"])
        role = get_object_or_404(Role, id=data["role_id"])
        ur = RBACService.assign_role(
            actor=request.user,
            target_user=target_user,
            role=role,
            restaurant_id=data.get("restaurant_id"),
            branch_id=data.get("branch_id"),
            reason=data.get("reason", ""),
        )
        return Response({"success": True, "data": UserRoleSerializer(ur).data}, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="revoke")
    def revoke(self, request):
        serializer = UserRoleAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        target_user = get_object_or_404(User, id=data["user_id"])
        role = get_object_or_404(Role, id=data["role_id"])
        RBACService.revoke_role(
            actor=request.user,
            target_user=target_user,
            role=role,
            restaurant_id=data.get("restaurant_id"),
            branch_id=data.get("branch_id"),
            reason=data.get("reason", ""),
        )
        return success_response(message="Role revoked successfully.")


class PermissionAuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PermissionAuditLog.objects.select_related("actor", "target_user", "role").all()
    serializer_class = PermissionAuditLogSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "audit.read"

"""Views for account management and self-service profile."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from common.responses import success_response

from .models import User
from .serializers import (
    AccountStatusHistorySerializer,
    AccountStatusUpdateSerializer,
    ProfileUpdateSerializer,
    UserCreateSerializer,
    UserSerializer,
)
from .services import AccountService


class UserAccountViewSet(viewsets.ModelViewSet):
    """Admin and self-service account management endpoints."""

    queryset = User.objects.select_related("profile").all()
    serializer_class = UserSerializer
    filterset_fields = ["status", "is_active", "is_email_verified"]
    search_fields = ["email", "full_name", "phone"]
    ordering_fields = ["created_at", "full_name", "email"]

    def get_permissions(self):
        if self.action in ("me", "update_me"):
            return [IsAuthenticated()]
        return [IsAuthenticated(), HasRBACPermission()]

    permission_map = {
        "list": "staff.manage",
        "retrieve": "staff.manage",
        "create": "staff.manage",
        "update": "staff.manage",
        "partial_update": "staff.manage",
        "destroy": "rbac.manage",
        "update_status": "staff.manage",
        "status_history": "staff.manage",
    }

    def create(self, request, *args, **kwargs):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = AccountService.create_account(
            email=data["email"],
            full_name=data["full_name"],
            password=data["password"],
            phone=data.get("phone"),
        )
        if data.get("role_slug"):
            RBACService.assign_role_by_slug(
                actor=request.user,
                target_user=user,
                role_slug=data["role_slug"],
                reason="Assigned during account creation",
            )
        return Response(
            {"success": True, "data": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        """Return currently authenticated user's full account, roles, and permissions."""
        return success_response(UserSerializer(request.user).data)

    @action(detail=False, methods=["patch", "put"], url_path="me/profile")
    def update_me(self, request):
        """Update authenticated user's own profile."""
        serializer = ProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AccountService.update_profile(request.user, serializer.validated_data)
        return success_response(UserSerializer(user).data, message="Profile updated successfully.")

    @action(detail=True, methods=["post"], url_path="status")
    def update_status(self, request, pk=None):
        """Activate, suspend, lock, or deactivate an account."""
        target_user = self.get_object()
        serializer = AccountStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = AccountService.update_status(
            user=target_user,
            new_status=serializer.validated_data["status"],
            actor=request.user,
            reason=serializer.validated_data.get("reason", ""),
        )
        return success_response(UserSerializer(updated).data, message="Account status updated.")

    @action(detail=True, methods=["get"], url_path="status-history")
    def status_history(self, request, pk=None):
        """Retrieve status change audit history for a user."""
        target_user = self.get_object()
        history = target_user.status_history.select_related("changed_by").all()
        return success_response(AccountStatusHistorySerializer(history, many=True).data)

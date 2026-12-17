"""URL routing for RBAC authorization module."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    PermissionAuditLogViewSet,
    PermissionViewSet,
    RoleViewSet,
    UserRoleViewSet,
)

router = DefaultRouter()
router.register(r"roles", RoleViewSet, basename="rbac-role")
router.register(r"permissions", PermissionViewSet, basename="rbac-permission")
router.register(r"user-roles", UserRoleViewSet, basename="rbac-user-role")
router.register(r"audit", PermissionAuditLogViewSet, basename="rbac-audit")

urlpatterns = [
    path("", include(router.urls)),
]

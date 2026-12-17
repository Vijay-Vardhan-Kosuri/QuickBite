"""DRF permission classes for QuickBite RBAC and resource ownership."""

from rest_framework.permissions import BasePermission

from .services import RBACService


class HasRBACPermission(BasePermission):
    """Checks view.permission_map[view.action] or view.required_permission against DB RBAC."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated or not request.user.is_active:
            return False
        if request.user.is_superuser:
            return True

        required = None
        permission_map = getattr(view, "permission_map", None)
        if permission_map and hasattr(view, "action"):
            required = permission_map.get(view.action)
        if required is None:
            required = getattr(view, "required_permission", None)

        if required is None:
            return True

        restaurant_id = (
            request.query_params.get("restaurant_id")
            or request.data.get("restaurant")
            or request.data.get("restaurant_id")
        )
        if isinstance(required, (list, tuple, set)):
            return any(RBACService.has_permission(request.user, perm, restaurant_id=restaurant_id) for perm in required)
        return RBACService.has_permission(request.user, required, restaurant_id=restaurant_id)


class IsSuperAdmin(BasePermission):
    """Restricts access strictly to Super Admin."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_superuser or RBACService.has_role(request.user, "super_admin"))
        )


class IsRestaurantOwnerOrAuthorizedStaff(BasePermission):
    """Object-level check ensuring restaurant users can only access their own restaurant."""

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True

        accessible_ids = RBACService.get_accessible_restaurant_ids(request.user)
        if accessible_ids is None:
            return True

        restaurant = getattr(obj, "restaurant", None) or obj
        restaurant_id = getattr(restaurant, "id", None)
        if getattr(restaurant, "owner_id", None) == request.user.id:
            return True
        return restaurant_id in accessible_ids

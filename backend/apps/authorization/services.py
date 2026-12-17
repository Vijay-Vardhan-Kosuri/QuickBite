"""RBAC service layer with privilege-escalation prevention and audit logging."""

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from common.exceptions import BusinessRuleViolation, ResourceOwnershipError

from .constants import PERMISSION_DEFINITIONS, ROLE_DEFINITIONS, ROLE_PERMISSION_MAP
from .models import Permission, PermissionAuditLog, Role, RolePermission, UserRole


class RBACService:
    """Centralized service for database-driven RBAC checks and management."""

    @staticmethod
    @transaction.atomic
    def seed_defaults() -> None:
        """Idempotently seed all 17 canonical roles, permissions, and mappings."""
        role_map = {}
        for r_def in ROLE_DEFINITIONS:
            role, _ = Role.objects.update_or_create(
                slug=r_def["slug"],
                defaults={
                    "name": r_def["name"],
                    "hierarchy_level": r_def["hierarchy_level"],
                    "is_system_role": r_def["is_system_role"],
                    "description": r_def["description"],
                    "is_active": True,
                },
            )
            role_map[role.slug] = role

        perm_map = {}
        for codename, name, module in PERMISSION_DEFINITIONS:
            perm, _ = Permission.objects.update_or_create(
                codename=codename,
                defaults={"name": name, "module": module},
            )
            perm_map[codename] = perm

        for role_slug, perm_codenames in ROLE_PERMISSION_MAP.items():
            role = role_map[role_slug]
            for codename in perm_codenames:
                RolePermission.objects.get_or_create(role=role, permission=perm_map[codename])

    @staticmethod
    def get_active_user_roles(user):
        """Return active, non-expired UserRole records for a user."""
        if not user or not user.is_authenticated:
            return UserRole.objects.none()
        now = timezone.now()
        return (
            UserRole.objects.select_related("role")
            .filter(user=user, is_active=True, role__is_active=True)
            .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
        )

    @staticmethod
    def get_user_permissions(user, restaurant_id=None, branch_id=None) -> set[str]:
        """Return all permission codenames granted to a user (optionally scoped)."""
        if not user or not user.is_authenticated or not user.is_active:
            return set()
        if user.is_superuser:
            return {p[0] for p in PERMISSION_DEFINITIONS} | set(Permission.objects.values_list("codename", flat=True))

        user_roles = RBACService.get_active_user_roles(user)
        if restaurant_id is not None:
            user_roles = user_roles.filter(Q(restaurant_id__isnull=True) | Q(restaurant_id=restaurant_id))
        if branch_id is not None:
            user_roles = user_roles.filter(Q(branch_id__isnull=True) | Q(branch_id=branch_id))

        role_ids = list(user_roles.values_list("role_id", flat=True))
        if not role_ids:
            return set()

        return set(RolePermission.objects.filter(role_id__in=role_ids).values_list("permission__codename", flat=True))

    @staticmethod
    def has_permission(user, codename: str, restaurant_id=None, branch_id=None) -> bool:
        """Check whether user holds a given permission codename."""
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True
        if RBACService.has_role(user, "super_admin"):
            return True
        return codename in RBACService.get_user_permissions(user, restaurant_id=restaurant_id, branch_id=branch_id)

    @staticmethod
    def has_role(user, role_slug: str) -> bool:
        """Check whether user holds an active role by slug."""
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser and role_slug == "super_admin":
            return True
        return RBACService.get_active_user_roles(user).filter(role__slug=role_slug).exists()

    @staticmethod
    def get_highest_authority_level(user) -> int:
        """Return lowest hierarchy_level (0 = highest authority) among user's roles."""
        if not user or not user.is_authenticated:
            return 999
        if user.is_superuser:
            return 0
        levels = list(RBACService.get_active_user_roles(user).values_list("role__hierarchy_level", flat=True))
        return min(levels) if levels else 999

    @staticmethod
    def get_accessible_restaurant_ids(user) -> list | None:
        """Return None if user has platform-wide access, or list of scoped restaurant UUIDs."""
        if not user or not user.is_authenticated:
            return []
        if user.is_superuser:
            return None
        active_roles = RBACService.get_active_user_roles(user)
        platform_roles = {
            "super_admin",
            "platform_admin",
            "operations_manager",
            "finance_manager",
            "finance_executive",
            "marketing_manager",
            "delivery_manager",
            "customer_support_agent",
            "auditor",
        }
        if active_roles.filter(role__slug__in=platform_roles, restaurant_id__isnull=True).exists():
            return None
        return list(active_roles.filter(restaurant_id__isnull=False).values_list("restaurant_id", flat=True).distinct())

    @staticmethod
    @transaction.atomic
    def assign_role(
        actor,
        target_user,
        role: Role,
        restaurant_id=None,
        branch_id=None,
        reason: str = "",
    ) -> UserRole:
        """Assign role to target_user with privilege-escalation prevention."""
        if actor is not None:
            actor_level = RBACService.get_highest_authority_level(actor)
            if role.slug == "super_admin" and not (actor.is_superuser or RBACService.has_role(actor, "super_admin")):
                raise ResourceOwnershipError("Only a Super Admin can assign the Super Admin role.")
            if not actor.is_superuser and actor_level >= role.hierarchy_level:
                raise ResourceOwnershipError(
                    "Privilege escalation denied: cannot assign a role of equal or higher authority."
                )

        user_role, created = UserRole.objects.update_or_create(
            user=target_user,
            role=role,
            restaurant_id=restaurant_id,
            branch_id=branch_id,
            defaults={"assigned_by": actor, "is_active": True},
        )
        PermissionAuditLog.objects.create(
            actor=actor,
            target_user=target_user,
            role=role,
            action=PermissionAuditLog.Action.ROLE_ASSIGNED,
            reason=reason,
            metadata={
                "restaurant_id": str(restaurant_id) if restaurant_id else None,
                "branch_id": str(branch_id) if branch_id else None,
                "created": created,
            },
        )
        return user_role

    @staticmethod
    @transaction.atomic
    def assign_role_by_slug(actor, target_user, role_slug: str, restaurant_id=None, branch_id=None, reason=""):
        """Convenience wrapper to assign a role by slug."""
        role = Role.objects.filter(slug=role_slug, is_active=True).first()
        if not role:
            raise BusinessRuleViolation(f"Role '{role_slug}' does not exist or is inactive.")
        return RBACService.assign_role(
            actor=actor,
            target_user=target_user,
            role=role,
            restaurant_id=restaurant_id,
            branch_id=branch_id,
            reason=reason,
        )

    @staticmethod
    @transaction.atomic
    def revoke_role(actor, target_user, role: Role, restaurant_id=None, branch_id=None, reason: str = "") -> None:
        """Revoke an active role assignment with privilege-escalation checks."""
        if actor is not None and not actor.is_superuser:
            actor_level = RBACService.get_highest_authority_level(actor)
            if actor_level >= role.hierarchy_level:
                raise ResourceOwnershipError("Cannot revoke a role of equal or higher authority.")
        qs = UserRole.objects.filter(user=target_user, role=role, is_active=True)
        if restaurant_id is not None:
            qs = qs.filter(restaurant_id=restaurant_id)
        if branch_id is not None:
            qs = qs.filter(branch_id=branch_id)
        qs.update(is_active=False)

        PermissionAuditLog.objects.create(
            actor=actor,
            target_user=target_user,
            role=role,
            action=PermissionAuditLog.Action.ROLE_REVOKED,
            reason=reason,
        )

    @staticmethod
    @transaction.atomic
    def create_role(actor, name: str, slug: str, hierarchy_level: int = 50, description: str = "") -> Role:
        """Create a custom role (only Super Admin or authorized RBAC manager)."""
        if actor and not actor.is_superuser:
            actor_level = RBACService.get_highest_authority_level(actor)
            if hierarchy_level <= actor_level:
                raise ResourceOwnershipError("Cannot create a role with higher or equal authority than your own.")
        if Role.objects.filter(Q(slug=slug) | Q(name=name)).exists():
            raise BusinessRuleViolation("Role with this name or slug already exists.")
        role = Role.objects.create(
            name=name,
            slug=slug,
            hierarchy_level=hierarchy_level,
            description=description,
            is_system_role=False,
        )
        PermissionAuditLog.objects.create(
            actor=actor,
            role=role,
            action=PermissionAuditLog.Action.ROLE_CREATED,
            reason=f"Created custom role {name}",
        )
        return role

    @staticmethod
    @transaction.atomic
    def set_role_permissions(actor, role: Role, permission_codenames: list[str]) -> Role:
        """Replace permissions assigned to a role."""
        if role.slug == "super_admin" and actor and not actor.is_superuser:
            raise ResourceOwnershipError("Only Super Admin can modify Super Admin permissions.")

        permissions = list(Permission.objects.filter(codename__in=permission_codenames))
        if len(permissions) != len(set(permission_codenames)):
            found = {p.codename for p in permissions}
            missing = set(permission_codenames) - found
            raise BusinessRuleViolation(f"Unknown permissions: {', '.join(sorted(missing))}")

        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p, granted_by=actor) for p in permissions]
        )
        PermissionAuditLog.objects.create(
            actor=actor,
            role=role,
            action=PermissionAuditLog.Action.PERMISSION_GRANTED,
            metadata={"permissions": permission_codenames},
        )
        return role

"""Service layer for restaurant onboarding, ownership checks, and staff management."""

from django.db import transaction
from django.utils.text import slugify

from apps.accounts.models import User
from apps.accounts.services import AccountService
from apps.audit_logs.models import AuditLog
from apps.authorization.services import RBACService
from common.exceptions import BusinessRuleViolation, ResourceOwnershipError

from .models import Restaurant, RestaurantEmployee


class RestaurantService:
    """Encapsulates restaurant lifecycle and strict ownership checks."""

    @staticmethod
    def assert_restaurant_access(user, restaurant: Restaurant) -> None:
        """Ensure user owns or is authorized for this restaurant (prevents cross-restaurant IDOR)."""
        if not user or not user.is_authenticated:
            raise ResourceOwnershipError()
        if user.is_superuser:
            return
        if restaurant.owner_id == user.id:
            return
        accessible_ids = RBACService.get_accessible_restaurant_ids(user)
        if accessible_ids is None:
            return
        if restaurant.id not in accessible_ids:
            raise ResourceOwnershipError("You do not have access to this restaurant's records.")

    @staticmethod
    @transaction.atomic
    def create_restaurant(owner, validated_data: dict) -> Restaurant:
        base_slug = slugify(validated_data["name"])
        slug = base_slug
        counter = 1
        while Restaurant.all_objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        restaurant = Restaurant.objects.create(
            owner=owner,
            slug=slug,
            **validated_data,
        )
        RBACService.assign_role_by_slug(
            actor=None,
            target_user=owner,
            role_slug="restaurant_owner",
            restaurant_id=restaurant.id,
            reason="Created restaurant",
        )
        AuditLog.record(owner, "RESTAURANT_CREATED", "Restaurant", restaurant.id, f"Created {restaurant.name}")
        return restaurant

    @staticmethod
    @transaction.atomic
    def verify_restaurant(actor, restaurant: Restaurant, status: str, notes: str = "") -> Restaurant:
        if status not in Restaurant.VerificationStatus.values:
            raise BusinessRuleViolation(f"Invalid verification status: {status}")
        restaurant.verification_status = status
        restaurant.save(update_fields=["verification_status", "updated_at"])
        AuditLog.record(
            actor,
            "RESTAURANT_VERIFICATION_UPDATED",
            "Restaurant",
            restaurant.id,
            f"Status changed to {status}",
            metadata={"notes": notes},
        )
        return restaurant

    @staticmethod
    @transaction.atomic
    def add_employee(
        actor,
        restaurant: Restaurant,
        email: str,
        full_name: str,
        role_slug: str,
        password: str = "QuickBite@123",
        branch=None,
        title: str = "",
    ) -> RestaurantEmployee:
        RestaurantService.assert_restaurant_access(actor, restaurant)
        allowed_staff_roles = {
            "restaurant_manager",
            "restaurant_staff",
            "kitchen_manager",
            "kitchen_staff",
            "inventory_manager",
        }
        if role_slug not in allowed_staff_roles:
            raise BusinessRuleViolation(f"Role '{role_slug}' is not a valid restaurant staff role.")

        user = User.objects.filter(email=email.lower()).first()
        if not user:
            user = AccountService.create_account(email=email, full_name=full_name, password=password)

        employee, _ = RestaurantEmployee.objects.update_or_create(
            restaurant=restaurant,
            user=user,
            defaults={"branch": branch, "role_slug": role_slug, "title": title, "is_active": True},
        )
        RBACService.assign_role_by_slug(
            actor=actor,
            target_user=user,
            role_slug=role_slug,
            restaurant_id=restaurant.id,
            branch_id=branch.id if branch else None,
            reason=f"Added as employee at {restaurant.name}",
        )
        return employee

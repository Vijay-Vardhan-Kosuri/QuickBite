"""Service layer for account management and status lifecycle."""

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from common.exceptions import BusinessRuleViolation, ResourceOwnershipError

from .models import AccountStatusHistory, User, UserProfile


class AccountService:
    """Encapsulates user account operations and security policies."""

    @staticmethod
    @transaction.atomic
    def create_account(
        email: str,
        full_name: str,
        password: str,
        phone: str | None = None,
        status: str = User.Status.ACTIVE,
        is_email_verified: bool = False,
        is_staff: bool = False,
    ) -> User:
        """Create a user and associated UserProfile atomically."""
        if User.objects.filter(email=email.lower()).exists():
            raise BusinessRuleViolation("An account with this email already exists.")
        if phone and User.objects.filter(phone=phone).exists():
            raise BusinessRuleViolation("An account with this phone number already exists.")

        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=full_name,
            phone=phone or None,
            status=status,
            is_active=status == User.Status.ACTIVE,
            is_email_verified=is_email_verified,
            is_staff=is_staff,
        )
        UserProfile.objects.create(user=user)
        return user

    @staticmethod
    @transaction.atomic
    def update_status(user: User, new_status: str, actor: User | None = None, reason: str = "") -> User:
        """Activate, suspend, lock, or deactivate an account with audit trail."""
        if new_status not in User.Status.values:
            raise BusinessRuleViolation(f"Invalid account status: {new_status}")

        if user.is_superuser and actor and not actor.is_superuser:
            raise ResourceOwnershipError("Only a Super Admin can modify a Super Admin account.")

        if actor and actor.id == user.id and new_status in (User.Status.SUSPENDED, User.Status.DEACTIVATED):
            raise BusinessRuleViolation("You cannot suspend or deactivate your own account.")

        previous_status = user.status
        user.status = new_status
        user.is_active = new_status == User.Status.ACTIVE
        if new_status == User.Status.ACTIVE:
            user.failed_login_attempts = 0
            user.locked_until = None
        user.save(update_fields=["status", "is_active", "failed_login_attempts", "locked_until", "updated_at"])

        AccountStatusHistory.objects.create(
            user=user,
            previous_status=previous_status,
            new_status=new_status,
            changed_by=actor,
            reason=reason,
        )
        return user

    @staticmethod
    def record_failed_login(user: User) -> None:
        """Increment failed login attempts and lock account if threshold reached."""
        threshold = getattr(settings, "ACCOUNT_LOCKOUT_THRESHOLD", 5)
        lock_minutes = getattr(settings, "ACCOUNT_LOCKOUT_MINUTES", 15)

        user.failed_login_attempts += 1
        update_fields = ["failed_login_attempts", "updated_at"]

        if user.failed_login_attempts >= threshold:
            user.locked_until = timezone.now() + timedelta(minutes=lock_minutes)
            user.status = User.Status.LOCKED
            update_fields.extend(["locked_until", "status"])

        user.save(update_fields=update_fields)

    @staticmethod
    def reset_failed_logins(user: User, ip_address: str | None = None) -> None:
        """Reset failed login counter on successful authentication."""
        user.failed_login_attempts = 0
        user.locked_until = None
        if user.status == User.Status.LOCKED:
            user.status = User.Status.ACTIVE
        if ip_address:
            user.last_login_ip = ip_address
        user.save(
            update_fields=[
                "failed_login_attempts",
                "locked_until",
                "status",
                "last_login_ip",
                "updated_at",
            ]
        )

    @staticmethod
    @transaction.atomic
    def update_profile(user: User, validated_data: dict) -> User:
        """Update user and nested profile fields."""
        profile_data = validated_data.pop("profile", None)
        for field in ("full_name", "phone"):
            if field in validated_data:
                setattr(user, field, validated_data[field])
        user.save()

        if profile_data is not None:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            for key, value in profile_data.items():
                setattr(profile, key, value)
            profile.save()
        return user

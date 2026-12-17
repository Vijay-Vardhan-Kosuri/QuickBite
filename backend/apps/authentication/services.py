"""Authentication service layer with JWT, lockout, verification, and password reset."""

from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.accounts.services import AccountService
from apps.authorization.services import RBACService
from common.exceptions import BusinessRuleViolation, QuickBiteError

from .models import VerificationToken


class AuthService:
    """Handles registration, login, token issuance, verification, and password reset."""

    SELF_REGISTERABLE_ROLES = {"customer", "restaurant_owner", "delivery_partner"}

    @staticmethod
    @transaction.atomic
    def register(
        email: str,
        full_name: str,
        password: str,
        phone: str | None = None,
        role_slug: str = "customer",
    ) -> dict:
        """Register a new user in an allowed self-service role."""
        if role_slug not in AuthService.SELF_REGISTERABLE_ROLES:
            raise BusinessRuleViolation(f"Role '{role_slug}' cannot be self-registered. Contact an administrator.")

        validate_password(password)
        user = AccountService.create_account(
            email=email,
            full_name=full_name,
            password=password,
            phone=phone,
            status=User.Status.ACTIVE,
        )
        RBACService.seed_defaults()
        RBACService.assign_role_by_slug(
            actor=None,
            target_user=user,
            role_slug=role_slug,
            reason="Self-registration",
        )
        token = VerificationToken.create_for_user(user, VerificationToken.Purpose.EMAIL_VERIFY)
        tokens = AuthService.issue_tokens(user)
        return {
            "user": user,
            "tokens": tokens,
            "verification_code": token.code,
        }

    @staticmethod
    def issue_tokens(user: User) -> dict:
        """Generate SimpleJWT access and refresh tokens with role claims."""
        refresh = RefreshToken.for_user(user)
        roles = list(RBACService.get_active_user_roles(user).values_list("role__slug", flat=True))
        refresh["email"] = user.email
        refresh["roles"] = roles
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    @staticmethod
    def login(email: str, password: str, ip_address: str | None = None) -> dict:
        """Authenticate user, enforce lockout policy, and issue JWT tokens."""
        user = User.objects.filter(email=email.lower()).first()
        if not user:
            raise AuthenticationFailed("Invalid email or password.")

        if user.is_locked:
            raise QuickBiteError(
                detail="Account is temporarily locked due to repeated failed login attempts.",
                code="account_locked",
            )

        if not user.is_active or user.status in (User.Status.SUSPENDED, User.Status.DEACTIVATED):
            raise AuthenticationFailed("This account is suspended or deactivated.")

        if not user.check_password(password):
            AccountService.record_failed_login(user)
            raise AuthenticationFailed("Invalid email or password.")

        AccountService.reset_failed_logins(user, ip_address=ip_address)
        return {
            "user": user,
            "tokens": AuthService.issue_tokens(user),
        }

    @staticmethod
    def logout(refresh_token: str) -> None:
        """Blacklist refresh token on logout."""
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError as exc:
            raise BusinessRuleViolation("Invalid or expired refresh token.") from exc

    @staticmethod
    @transaction.atomic
    def verify_code(code: str, purpose: str) -> User:
        """Verify an email or phone verification code."""
        token = VerificationToken.objects.select_related("user").filter(code=code, purpose=purpose).first()
        if not token or not token.is_valid:
            raise BusinessRuleViolation("Invalid or expired verification code.")
        token.is_used = True
        token.save(update_fields=["is_used", "updated_at"])

        user = token.user
        if purpose == VerificationToken.Purpose.EMAIL_VERIFY:
            user.is_email_verified = True
            user.save(update_fields=["is_email_verified", "updated_at"])
        elif purpose == VerificationToken.Purpose.PHONE_VERIFY:
            user.is_phone_verified = True
            user.save(update_fields=["is_phone_verified", "updated_at"])
        return user

    @staticmethod
    def request_password_reset(email: str) -> str | None:
        """Create a password reset token if user exists (no user enumeration)."""
        user = User.objects.filter(email=email.lower(), is_active=True).first()
        if not user:
            return None
        token = VerificationToken.create_for_user(user, VerificationToken.Purpose.PASSWORD_RESET, ttl_minutes=30)
        return token.code

    @staticmethod
    @transaction.atomic
    def confirm_password_reset(code: str, new_password: str) -> User:
        """Validate reset token and update password."""
        token = (
            VerificationToken.objects.select_related("user")
            .filter(code=code, purpose=VerificationToken.Purpose.PASSWORD_RESET)
            .first()
        )
        if not token or not token.is_valid:
            raise BusinessRuleViolation("Invalid or expired password reset token.")

        validate_password(new_password, token.user)
        token.user.set_password(new_password)
        token.user.failed_login_attempts = 0
        token.user.locked_until = None
        if token.user.status == User.Status.LOCKED:
            token.user.status = User.Status.ACTIVE
        token.user.save()

        token.is_used = True
        token.save(update_fields=["is_used", "updated_at"])
        return token.user

    @staticmethod
    def change_password(user: User, current_password: str, new_password: str) -> None:
        """Change password for an authenticated user."""
        if not user.check_password(current_password):
            raise BusinessRuleViolation("Current password is incorrect.")
        validate_password(new_password, user)
        user.set_password(new_password)
        user.save(update_fields=["password", "updated_at"])

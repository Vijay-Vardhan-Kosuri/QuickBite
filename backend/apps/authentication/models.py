"""Models for email/phone verification and password reset tokens."""

import secrets
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from common.models import TimeStampedModel


class VerificationToken(TimeStampedModel):
    """Stores time-limited verification and password reset codes."""

    class Purpose(models.TextChoices):
        EMAIL_VERIFY = "EMAIL_VERIFY", "Email Verification"
        PHONE_VERIFY = "PHONE_VERIFY", "Phone Verification"
        PASSWORD_RESET = "PASSWORD_RESET", "Password Reset"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="verification_tokens",
    )
    purpose = models.CharField(max_length=30, choices=Purpose.choices, db_index=True)
    code = models.CharField(max_length=64, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = "qb_verification_tokens"
        ordering = ["-created_at"]

    @classmethod
    def generate_code(cls, purpose: str) -> str:
        if purpose == cls.Purpose.PHONE_VERIFY:
            return f"{secrets.randbelow(900000) + 100000}"
        return secrets.token_urlsafe(24)

    @classmethod
    def create_for_user(cls, user, purpose: str, ttl_minutes: int = 30):
        cls.objects.filter(user=user, purpose=purpose, is_used=False).update(is_used=True)
        return cls.objects.create(
            user=user,
            purpose=purpose,
            code=cls.generate_code(purpose),
            expires_at=timezone.now() + timedelta(minutes=ttl_minutes),
        )

    @property
    def is_valid(self) -> bool:
        return not self.is_used and self.expires_at > timezone.now()

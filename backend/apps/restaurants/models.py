"""Restaurant, employee, and verification document models."""

from decimal import Decimal

from django.conf import settings
from django.db import models

from common.models import SoftDeleteModel, TimeStampedModel


class Restaurant(SoftDeleteModel):
    """Core restaurant entity with verification, commission, and operational status."""

    class VerificationStatus(models.TextChoices):
        PENDING = "PENDING", "Pending Verification"
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"
        SUSPENDED = "SUSPENDED", "Suspended"

    class PriceTier(models.TextChoices):
        BUDGET = "$", "Budget ($)"
        MODERATE = "$$", "Moderate ($$)"
        UPSCALE = "$$$", "Upscale ($$$)"
        FINE_DINING = "$$$$", "Fine Dining ($$$$)"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_restaurants",
    )
    name = models.CharField(max_length=150, db_index=True)
    slug = models.SlugField(max_length=170, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    cuisine_type = models.CharField(max_length=100, db_index=True)
    price_tier = models.CharField(max_length=5, choices=PriceTier.choices, default=PriceTier.MODERATE)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    logo_url = models.URLField(blank=True, default="")
    cover_image_url = models.URLField(blank=True, default="")
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )
    is_active = models.BooleanField(default=True, db_index=True)
    is_accepting_orders = models.BooleanField(default=True, db_index=True)
    is_veg_only = models.BooleanField(default=False, db_index=True)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal("0.00"))
    total_reviews = models.PositiveIntegerField(default=0)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("15.00"))
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    avg_prep_time_minutes = models.PositiveIntegerField(default=25)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("30.00"))

    class Meta:
        db_table = "qb_restaurants"
        ordering = ["-average_rating", "name"]
        indexes = [
            models.Index(fields=["verification_status", "is_active", "is_accepting_orders"]),
            models.Index(fields=["cuisine_type", "price_tier"]),
        ]

    def __str__(self):
        return self.name


class RestaurantEmployee(TimeStampedModel):
    """Links users to restaurants/branches with operational roles."""

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="employees")
    branch = models.ForeignKey(
        "restaurant_branches.RestaurantBranch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="restaurant_employments",
    )
    role_slug = models.CharField(max_length=80)
    title = models.CharField(max_length=100, blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "qb_restaurant_employees"
        unique_together = [("restaurant", "user")]


class RestaurantDocument(TimeStampedModel):
    """Compliance & onboarding documents submitted by restaurants."""

    class DocType(models.TextChoices):
        LICENSE = "LICENSE", "Business License"
        FSSAI = "FSSAI", "Food Safety Certificate"
        TAX_ID = "TAX_ID", "Tax Registration"
        BANK_PROOF = "BANK_PROOF", "Bank Account Proof"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="documents")
    doc_type = models.CharField(max_length=30, choices=DocType.choices)
    document_number = models.CharField(max_length=100)
    file_url = models.URLField(blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_restaurant_docs",
    )
    review_notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "qb_restaurant_documents"

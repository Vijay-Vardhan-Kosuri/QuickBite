import secrets
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.commissions.models import Commission
from common.exceptions import BusinessRuleViolation

from .models import RestaurantSettlement


class SettlementService:
    @staticmethod
    @transaction.atomic
    def generate_for_restaurant(restaurant, actor=None) -> RestaurantSettlement:
        unsettled = list(
            Commission.objects.select_for_update().filter(restaurant=restaurant, status=Commission.Status.RECORDED)
        )
        if not unsettled:
            raise BusinessRuleViolation("No unsettled commissions found for this restaurant.")

        gross = sum((c.gross_amount for c in unsettled), Decimal("0.00"))
        comm = sum((c.commission_amount for c in unsettled), Decimal("0.00"))
        net = sum((c.net_restaurant_amount for c in unsettled), Decimal("0.00"))

        today = timezone.now().date()
        settlement = RestaurantSettlement.objects.create(
            restaurant=restaurant,
            period_start=unsettled[0].created_at.date(),
            period_end=today,
            gross_amount=gross,
            commission_deducted=comm,
            net_payout_amount=net,
            processed_by=actor if actor and getattr(actor, "is_authenticated", False) else None,
        )
        Commission.objects.filter(id__in=[c.id for c in unsettled]).update(status=Commission.Status.SETTLED)
        return settlement

    @staticmethod
    @transaction.atomic
    def mark_paid(settlement: RestaurantSettlement, actor, reference_number: str = "") -> RestaurantSettlement:
        settlement.status = RestaurantSettlement.Status.PAID
        settlement.paid_at = timezone.now()
        settlement.processed_by = actor
        settlement.reference_number = reference_number or f"STL-{secrets.token_hex(5).upper()}"
        settlement.save()
        return settlement

"""Delivery assignment, pickup, and completion service."""

import secrets
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.delivery_partners.models import DeliveryEarning, DeliveryPartnerProfile
from apps.notifications.services import NotificationService
from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from common.exceptions import BusinessRuleViolation, ResourceOwnershipError

from .models import DeliveryAssignment


class DeliveryService:
    @staticmethod
    @transaction.atomic
    def assign_partner(order: Order, partner: DeliveryPartnerProfile, actor) -> DeliveryAssignment:
        if order.status not in (Order.Status.READY_FOR_PICKUP, Order.Status.PREPARING, Order.Status.ACCEPTED):
            raise BusinessRuleViolation(f"Order {order.order_number} is not ready for delivery assignment.")
        if partner.verification_status != DeliveryPartnerProfile.VerificationStatus.VERIFIED:
            raise BusinessRuleViolation("Cannot assign an unverified delivery partner.")

        existing = DeliveryAssignment.objects.filter(order=order).first()
        if existing and existing.status not in (
            DeliveryAssignment.Status.REJECTED,
            DeliveryAssignment.Status.CANCELLED,
        ):
            raise BusinessRuleViolation("Order already has an active delivery assignment.")

        otp = f"{secrets.randbelow(9000) + 1000}"
        if existing:
            existing.partner = partner
            existing.assigned_by = actor
            existing.status = DeliveryAssignment.Status.ASSIGNED
            existing.rejection_reason = ""
            existing.delivery_otp = otp
            existing.save()
            assignment = existing
        else:
            assignment = DeliveryAssignment.objects.create(
                order=order,
                partner=partner,
                assigned_by=actor,
                delivery_otp=otp,
            )

        if order.status == Order.Status.READY_FOR_PICKUP:
            OrderStateMachine.transition(order, Order.Status.DELIVERY_ASSIGNED, actor=actor, reason="Partner assigned")

        NotificationService.create_notification(
            partner.user,
            "New Delivery Assignment",
            f"You have been assigned order {order.order_number} from {order.restaurant.name}.",
            category="DELIVERY",
        )
        return assignment

    @staticmethod
    def _assert_partner(assignment: DeliveryAssignment, user) -> None:
        if assignment.partner.user_id != user.id and not user.is_superuser:
            raise ResourceOwnershipError("You are not assigned to this delivery.")

    @staticmethod
    @transaction.atomic
    def respond(assignment: DeliveryAssignment, user, accept: bool = True, reason: str = "") -> DeliveryAssignment:
        DeliveryService._assert_partner(assignment, user)
        if assignment.status != DeliveryAssignment.Status.ASSIGNED:
            raise BusinessRuleViolation("Assignment is no longer pending acceptance.")
        if accept:
            assignment.status = DeliveryAssignment.Status.ACCEPTED
            assignment.accepted_at = timezone.now()
            assignment.save(update_fields=["status", "accepted_at", "updated_at"])
        else:
            assignment.status = DeliveryAssignment.Status.REJECTED
            assignment.rejection_reason = reason
            assignment.save(update_fields=["status", "rejection_reason", "updated_at"])
            assignment.order.refresh_from_db()
            if assignment.order.status == Order.Status.DELIVERY_ASSIGNED:
                OrderStateMachine.transition(
                    assignment.order,
                    Order.Status.READY_FOR_PICKUP,
                    actor=user,
                    reason=f"Partner rejected: {reason}",
                )
        return assignment

    @staticmethod
    @transaction.atomic
    def confirm_pickup(assignment: DeliveryAssignment, user) -> DeliveryAssignment:
        DeliveryService._assert_partner(assignment, user)
        assignment.status = DeliveryAssignment.Status.PICKED_UP
        assignment.picked_up_at = timezone.now()
        assignment.save(update_fields=["status", "picked_up_at", "updated_at"])
        if assignment.order.status in (Order.Status.READY_FOR_PICKUP, Order.Status.DELIVERY_ASSIGNED):
            OrderStateMachine.transition(assignment.order, Order.Status.PICKED_UP, actor=user, reason="Picked up")
        return assignment

    @staticmethod
    @transaction.atomic
    def mark_out_for_delivery(assignment: DeliveryAssignment, user) -> DeliveryAssignment:
        DeliveryService._assert_partner(assignment, user)
        assignment.status = DeliveryAssignment.Status.OUT_FOR_DELIVERY
        assignment.save(update_fields=["status", "updated_at"])
        if assignment.order.status == Order.Status.PICKED_UP:
            OrderStateMachine.transition(assignment.order, Order.Status.OUT_FOR_DELIVERY, actor=user)
        return assignment

    @staticmethod
    @transaction.atomic
    def complete_delivery(assignment: DeliveryAssignment, user) -> DeliveryAssignment:
        DeliveryService._assert_partner(assignment, user)
        assignment.status = DeliveryAssignment.Status.DELIVERED
        assignment.delivered_at = timezone.now()
        assignment.save(update_fields=["status", "delivered_at", "updated_at"])

        if assignment.order.status in (Order.Status.PICKED_UP, Order.Status.OUT_FOR_DELIVERY):
            OrderStateMachine.transition(
                assignment.order, Order.Status.DELIVERED, actor=user, reason="Delivered to customer"
            )

        base_fee = Decimal("35.00")
        distance_bonus = Decimal("15.00")
        total = base_fee + distance_bonus
        DeliveryEarning.objects.get_or_create(
            order=assignment.order,
            defaults={
                "partner": assignment.partner,
                "base_fee": base_fee,
                "distance_bonus": distance_bonus,
                "total_earning": total,
            },
        )
        assignment.partner.total_deliveries += 1
        assignment.partner.total_earnings += total
        assignment.partner.save(update_fields=["total_deliveries", "total_earnings", "updated_at"])
        return assignment

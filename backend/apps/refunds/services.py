"""Refund request and finance approval/sandbox processing service."""

import secrets
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.audit_logs.models import AuditLog
from apps.notifications.services import NotificationService
from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from apps.payments.models import Payment
from common.exceptions import BusinessRuleViolation, ResourceOwnershipError

from .models import Refund


class RefundService:
    @staticmethod
    @transaction.atomic
    def request_refund(order: Order, user, amount: Decimal | None = None, reason: str = "") -> Refund:
        if order.customer_id != user.id and not user.is_superuser:
            raise ResourceOwnershipError("You can only request refunds for your own orders.")

        payment = order.payments.filter(status=Payment.Status.SUCCESS).first()
        if not payment:
            raise BusinessRuleViolation("No successful payment found for this order.")

        refund_amount = Decimal(amount) if amount is not None else payment.amount
        if refund_amount <= Decimal("0.00") or refund_amount > payment.amount:
            raise BusinessRuleViolation("Refund amount must be positive and cannot exceed paid amount.")

        if order.status in (Order.Status.DELIVERED, Order.Status.CANCELLED, Order.Status.REJECTED):
            OrderStateMachine.transition(order, Order.Status.REFUND_REQUESTED, actor=user, reason=reason)
        elif order.status != Order.Status.REFUND_REQUESTED:
            raise BusinessRuleViolation(f"Order in status {order.status} is not eligible for refund request.")

        payment.status = Payment.Status.REFUND_PENDING
        payment.save(update_fields=["status", "updated_at"])

        return Refund.objects.create(
            payment=payment,
            order=order,
            requested_by=user,
            amount=refund_amount,
            reason=reason or "Customer requested refund",
        )

    @staticmethod
    @transaction.atomic
    def process_refund(refund: Refund, finance_actor, approve: bool = True, notes: str = "") -> Refund:
        refund = Refund.objects.select_for_update().select_related("payment", "order").get(id=refund.id)
        if refund.status not in (Refund.Status.REQUESTED, Refund.Status.APPROVED):
            raise BusinessRuleViolation("This refund has already been finalized.")

        refund.approved_by = finance_actor
        refund.admin_notes = notes
        refund.processed_at = timezone.now()

        if not approve:
            refund.status = Refund.Status.REJECTED
            refund.save()
            NotificationService.create_notification(
                refund.requested_by,
                "Refund Request Update",
                f"Your refund request for order {refund.order.order_number} was declined: {notes}",
                category="PAYMENT",
            )
            return refund

        refund.status = Refund.Status.COMPLETED
        refund.gateway_refund_id = f"RFND-{secrets.token_hex(6).upper()}"
        refund.save()

        payment = refund.payment
        payment.status = (
            Payment.Status.REFUNDED if refund.amount >= payment.amount else Payment.Status.PARTIALLY_REFUNDED
        )
        payment.save(update_fields=["status", "updated_at"])

        if refund.order.status == Order.Status.REFUND_REQUESTED:
            OrderStateMachine.transition(
                refund.order, Order.Status.REFUNDED, actor=finance_actor, reason="Refund completed"
            )

        AuditLog.record(finance_actor, "REFUND_COMPLETED", "Refund", refund.id, f"Refunded {refund.amount}")
        NotificationService.create_notification(
            refund.requested_by,
            "Refund Processed",
            f"Refund of {refund.amount} for order {refund.order.order_number} has been processed.",
            category="PAYMENT",
        )
        return refund

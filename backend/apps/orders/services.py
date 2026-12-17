"""Order placement, centralized state machine, cancellation, and reorder services."""

import secrets
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.coupons.models import CouponUsage
from apps.customers.models import CustomerAddress, CustomerProfile
from apps.order_items.models import OrderItem
from apps.restaurants.services import RestaurantService
from apps.shopping_cart.services import CartService
from common.exceptions import (
    BusinessRuleViolation,
    ResourceOwnershipError,
    StateTransitionError,
)

from .models import Order, OrderStatusHistory


class OrderStateMachine:
    """Enforces valid order lifecycle transitions with audit history."""

    VALID_TRANSITIONS = {
        Order.Status.CART: {Order.Status.PENDING_PAYMENT, Order.Status.PLACED, Order.Status.CANCELLED},
        Order.Status.PENDING_PAYMENT: {Order.Status.PLACED, Order.Status.CANCELLED},
        Order.Status.PLACED: {
            Order.Status.CONFIRMED,
            Order.Status.ACCEPTED,
            Order.Status.REJECTED,
            Order.Status.CANCELLED,
        },
        Order.Status.CONFIRMED: {Order.Status.ACCEPTED, Order.Status.REJECTED, Order.Status.CANCELLED},
        Order.Status.ACCEPTED: {Order.Status.PREPARING, Order.Status.CANCELLED},
        Order.Status.PREPARING: {Order.Status.READY_FOR_PICKUP, Order.Status.CANCELLED},
        Order.Status.READY_FOR_PICKUP: {Order.Status.DELIVERY_ASSIGNED, Order.Status.PICKED_UP},
        Order.Status.DELIVERY_ASSIGNED: {Order.Status.PICKED_UP, Order.Status.READY_FOR_PICKUP},
        Order.Status.PICKED_UP: {Order.Status.OUT_FOR_DELIVERY, Order.Status.DELIVERED},
        Order.Status.OUT_FOR_DELIVERY: {Order.Status.DELIVERED},
        Order.Status.DELIVERED: {Order.Status.REFUND_REQUESTED},
        Order.Status.CANCELLED: {Order.Status.REFUND_REQUESTED, Order.Status.REFUNDED},
        Order.Status.REJECTED: {Order.Status.REFUND_REQUESTED, Order.Status.REFUNDED},
        Order.Status.REFUND_REQUESTED: {Order.Status.REFUNDED},
        Order.Status.REFUNDED: set(),
    }

    CUSTOMER_CANCELLABLE_STATUSES = {
        Order.Status.PENDING_PAYMENT,
        Order.Status.PLACED,
        Order.Status.CONFIRMED,
        Order.Status.ACCEPTED,
    }

    @classmethod
    @transaction.atomic
    def transition(
        cls,
        order: Order,
        new_status: str,
        actor=None,
        reason: str = "",
        metadata: dict | None = None,
    ) -> Order:
        order = Order.objects.select_for_update().get(id=order.id)
        allowed = cls.VALID_TRANSITIONS.get(order.status, set())
        if new_status not in allowed:
            raise StateTransitionError(
                f"Cannot transition order {order.order_number} from {order.status} to {new_status}."
            )

        prev_status = order.status
        order.status = new_status
        if new_status == Order.Status.PLACED and not order.placed_at:
            order.placed_at = timezone.now()
        if new_status == Order.Status.DELIVERED:
            order.delivered_at = timezone.now()
        if new_status in (Order.Status.CANCELLED, Order.Status.REJECTED) and reason:
            order.cancellation_reason = reason
        order.save()

        OrderStatusHistory.objects.create(
            order=order,
            previous_status=prev_status,
            new_status=new_status,
            updated_by=actor if actor and getattr(actor, "is_authenticated", False) else None,
            reason=reason,
            metadata=metadata or {},
        )

        # Side effects
        if new_status == Order.Status.ACCEPTED:
            from apps.kitchen_management.services import KitchenService

            KitchenService.create_ticket_for_order(order)

        if new_status == Order.Status.DELIVERED:
            profile, _ = CustomerProfile.objects.get_or_create(user=order.customer)
            profile.total_orders += 1
            profile.loyalty_points += int(order.grand_total // 10)
            profile.save(update_fields=["total_orders", "loyalty_points", "updated_at"])
            from apps.commissions.services import CommissionService

            CommissionService.record_for_order(order)

        from apps.notifications.services import NotificationService

        NotificationService.notify_order_status_change(order, new_status)
        return order


class OrderService:
    """Handles checkout, order placement, cancellation, and reordering."""

    @staticmethod
    def _generate_order_number() -> str:
        ts = timezone.now().strftime("%Y%m%d")
        rand = secrets.token_hex(3).upper()
        return f"QB-{ts}-{rand}"

    @staticmethod
    @transaction.atomic
    def place_order_from_cart(
        user,
        address_id,
        payment_method: str = "UPI",
        delivery_instructions: str = "",
    ) -> Order:
        summary = CartService.get_summary(user)
        if not summary["items"]:
            raise BusinessRuleViolation("Your cart is empty.")

        cart = CartService.get_or_create_cart(user)
        restaurant = cart.restaurant
        if not restaurant or not restaurant.is_accepting_orders:
            raise BusinessRuleViolation("Restaurant is not accepting orders right now.")

        subtotal = Decimal(summary["subtotal"])
        if subtotal < restaurant.min_order_amount:
            raise BusinessRuleViolation(f"Minimum order amount for {restaurant.name} is {restaurant.min_order_amount}.")

        address = CustomerAddress.objects.filter(id=address_id, user=user).first()
        if not address:
            raise BusinessRuleViolation("Valid delivery address is required.")

        address_snapshot = {
            "label": address.label,
            "recipient_name": address.recipient_name or user.full_name,
            "recipient_phone": address.recipient_phone or user.phone or "",
            "street_address": address.street_address,
            "apartment": address.apartment,
            "city": address.city,
            "state": address.state,
            "postal_code": address.postal_code,
            "latitude": str(address.latitude) if address.latitude else None,
            "longitude": str(address.longitude) if address.longitude else None,
        }

        initial_status = Order.Status.PLACED if payment_method == "COD" else Order.Status.PENDING_PAYMENT

        order = Order.objects.create(
            order_number=OrderService._generate_order_number(),
            customer=user,
            restaurant=restaurant,
            branch=restaurant.branches.filter(is_primary=True).first(),
            delivery_address=address,
            delivery_address_snapshot=address_snapshot,
            status=initial_status,
            payment_method=payment_method,
            subtotal=subtotal,
            discount_amount=Decimal(summary["discount_amount"]),
            delivery_fee=Decimal(summary["delivery_fee"]),
            tax_amount=Decimal(summary["tax_amount"]),
            grand_total=Decimal(summary["grand_total"]),
            coupon=cart.coupon,
            delivery_instructions=delivery_instructions or address.delivery_instructions,
            estimated_delivery_minutes=restaurant.avg_prep_time_minutes + 20,
            placed_at=timezone.now() if initial_status == Order.Status.PLACED else None,
        )

        for cart_item in cart.items.select_related("food_item").all():
            OrderItem.objects.create(
                order=order,
                food_item=cart_item.food_item,
                food_item_name=cart_item.food_item.name,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
                customization_price=cart_item.customization_price,
                selected_options=cart_item.selected_options,
                special_instructions=cart_item.special_instructions,
                line_total=cart_item.line_total.quantize(Decimal("0.01")),
            )

        if cart.coupon and Decimal(summary["discount_amount"]) > Decimal("0.00"):
            CouponUsage.objects.create(
                coupon=cart.coupon,
                user=user,
                order_id=order.id,
                discount_applied=Decimal(summary["discount_amount"]),
            )
            cart.coupon.used_count += 1
            cart.coupon.save(update_fields=["used_count", "updated_at"])

        OrderStatusHistory.objects.create(
            order=order,
            previous_status=Order.Status.CART,
            new_status=initial_status,
            updated_by=user,
            reason="Order created from checkout",
        )

        CartService.clear_cart(user)
        if initial_status == Order.Status.PLACED:
            from apps.notifications.services import NotificationService

            NotificationService.notify_order_status_change(order, Order.Status.PLACED)
        return order

    @staticmethod
    def cancel_order(order: Order, actor, reason: str = "Cancelled by user") -> Order:
        if order.customer_id == actor.id and not actor.is_superuser:
            if order.status not in OrderStateMachine.CUSTOMER_CANCELLABLE_STATUSES:
                raise BusinessRuleViolation("Order cannot be cancelled after kitchen preparation has started.")
        else:
            RestaurantService.assert_restaurant_access(actor, order.restaurant)
        return OrderStateMachine.transition(order, Order.Status.CANCELLED, actor=actor, reason=reason)

    @staticmethod
    @transaction.atomic
    def reorder(user, order_id) -> dict:
        order = Order.objects.prefetch_related("items__food_item").filter(id=order_id, customer=user).first()
        if not order:
            raise ResourceOwnershipError("Order not found.")
        CartService.clear_cart(user)
        for item in order.items.all():
            if item.food_item and item.food_item.is_available:
                opt_ids = [o["id"] for o in item.selected_options if "id" in o]
                CartService.add_item(
                    user=user,
                    food_item_id=item.food_item.id,
                    quantity=item.quantity,
                    selected_option_ids=opt_ids,
                    special_instructions=item.special_instructions,
                    clear_if_different_restaurant=True,
                )
        return CartService.get_summary(user)

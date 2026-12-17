"""Backend coupon validation and discount calculation service."""

from decimal import Decimal

from django.utils import timezone

from common.exceptions import BusinessRuleViolation

from .models import Coupon, CouponUsage


class CouponService:
    @staticmethod
    def validate_and_calculate(code: str, user, restaurant, subtotal: Decimal) -> tuple[Coupon, Decimal]:
        coupon = Coupon.objects.filter(code=code.strip().upper(), is_active=True).first()
        if not coupon:
            raise BusinessRuleViolation("Invalid or inactive coupon code.")

        now = timezone.now()
        if now < coupon.valid_from or now > coupon.valid_until:
            raise BusinessRuleViolation("This coupon has expired or is not yet active.")

        if coupon.used_count >= coupon.usage_limit:
            raise BusinessRuleViolation("This coupon has reached its maximum usage limit.")

        if coupon.restaurant_id and restaurant and coupon.restaurant_id != restaurant.id:
            raise BusinessRuleViolation("This coupon is not valid for the selected restaurant.")

        if subtotal < coupon.min_order_value:
            raise BusinessRuleViolation(f"Minimum order value of {coupon.min_order_value} is required for this coupon.")

        user_usages = CouponUsage.objects.filter(coupon=coupon, user=user).count()
        if user_usages >= coupon.per_customer_limit:
            raise BusinessRuleViolation("You have already used this coupon the maximum number of times.")

        if coupon.is_first_order_only:
            from apps.orders.models import Order

            has_prior = Order.objects.filter(customer=user).exclude(status__in=["CART", "CANCELLED"]).exists()
            if has_prior:
                raise BusinessRuleViolation("This coupon is valid only on your first order.")

        if coupon.discount_type == Coupon.DiscountType.PERCENTAGE:
            discount = (subtotal * coupon.discount_value / Decimal("100.00")).quantize(Decimal("0.01"))
            if coupon.max_discount_amount is not None:
                discount = min(discount, coupon.max_discount_amount)
        else:
            discount = min(coupon.discount_value, subtotal)

        return coupon, discount

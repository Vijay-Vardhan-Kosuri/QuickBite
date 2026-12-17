from decimal import Decimal

from .models import Commission


class CommissionService:
    @staticmethod
    def record_for_order(order) -> Commission:
        existing = Commission.objects.filter(order=order).first()
        if existing:
            return existing
        rate = order.restaurant.commission_rate
        gross = order.subtotal - order.discount_amount
        gross = max(gross, Decimal("0.00"))
        comm_amount = (gross * rate / Decimal("100.00")).quantize(Decimal("0.01"))
        net_amount = (gross - comm_amount).quantize(Decimal("0.01"))
        return Commission.objects.create(
            order=order,
            restaurant=order.restaurant,
            gross_amount=gross,
            commission_rate=rate,
            commission_amount=comm_amount,
            net_restaurant_amount=net_amount,
        )

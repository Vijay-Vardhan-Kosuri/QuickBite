import secrets

from django.utils import timezone

from .models import Invoice


class InvoiceService:
    @staticmethod
    def create_for_order(order) -> Invoice:
        existing = Invoice.objects.filter(order=order).first()
        if existing:
            return existing
        inv_num = f"INV-{timezone.now().strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
        return Invoice.objects.create(
            order=order,
            invoice_number=inv_num,
            customer=order.customer,
            restaurant=order.restaurant,
            subtotal=order.subtotal,
            discount_amount=order.discount_amount,
            delivery_fee=order.delivery_fee,
            tax_amount=order.tax_amount,
            grand_total=order.grand_total,
        )

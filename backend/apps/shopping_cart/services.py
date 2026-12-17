"""Shopping cart business logic and backend price calculation."""

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.coupons.services import CouponService
from apps.food_customization.models import CustomizationOption
from apps.food_items.models import FoodItem
from apps.subscriptions.models import CustomerSubscription
from common.exceptions import BusinessRuleViolation

from .models import CartItem, ShoppingCart


class CartService:
    TAX_RATE = Decimal("0.05")  # 5% GST

    @staticmethod
    def get_or_create_cart(user) -> ShoppingCart:
        cart, _ = ShoppingCart.objects.get_or_create(user=user)
        return cart

    @staticmethod
    @transaction.atomic
    def add_item(
        user,
        food_item_id,
        quantity: int = 1,
        selected_option_ids: list | None = None,
        special_instructions: str = "",
        clear_if_different_restaurant: bool = False,
    ) -> ShoppingCart:
        if quantity < 1 or quantity > 50:
            raise BusinessRuleViolation("Quantity must be between 1 and 50.")

        food_item = FoodItem.objects.select_related("restaurant").filter(id=food_item_id).first()
        if not food_item or not food_item.is_available:
            raise BusinessRuleViolation("This food item is currently unavailable.")
        if not food_item.restaurant.is_accepting_orders:
            raise BusinessRuleViolation("This restaurant is currently not accepting orders.")

        cart = CartService.get_or_create_cart(user)
        if cart.restaurant_id and cart.restaurant_id != food_item.restaurant_id:
            if clear_if_different_restaurant:
                cart.items.all().delete()
                cart.coupon = None
            else:
                raise BusinessRuleViolation(
                    "Your cart contains items from another restaurant. Clear cart before switching."
                )

        cart.restaurant = food_item.restaurant
        cart.save(update_fields=["restaurant", "updated_at"])

        option_ids = [str(oid) for oid in (selected_option_ids or [])]
        selected_options_snapshot = []
        customization_price = Decimal("0.00")

        if option_ids:
            options = list(
                CustomizationOption.objects.select_related("group").filter(
                    id__in=option_ids,
                    group__food_item=food_item,
                    is_available=True,
                )
            )
            if len(options) != len(set(option_ids)):
                raise BusinessRuleViolation("One or more selected customization options are invalid or unavailable.")
            for opt in options:
                customization_price += opt.additional_price
                selected_options_snapshot.append(
                    {
                        "id": str(opt.id),
                        "group": opt.group.name,
                        "name": opt.name,
                        "additional_price": str(opt.additional_price),
                    }
                )

        # Validate required customization groups
        for group in food_item.customization_groups.filter(is_required=True):
            chosen_in_group = [o for o in selected_options_snapshot if o["group"] == group.name]
            if len(chosen_in_group) < max(1, group.min_selections):
                raise BusinessRuleViolation(f"Please select an option for '{group.name}'.")

        CartItem.objects.create(
            cart=cart,
            food_item=food_item,
            quantity=quantity,
            selected_options=selected_options_snapshot,
            unit_price=food_item.effective_price,
            customization_price=customization_price,
            special_instructions=special_instructions,
        )
        return cart

    @staticmethod
    @transaction.atomic
    def update_item_quantity(user, cart_item_id, quantity: int) -> ShoppingCart:
        cart = CartService.get_or_create_cart(user)
        item = CartItem.objects.filter(id=cart_item_id, cart=cart).first()
        if not item:
            raise BusinessRuleViolation("Cart item not found.")
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = min(quantity, 50)
            item.save(update_fields=["quantity", "updated_at"])

        if not cart.items.exists():
            cart.restaurant = None
            cart.coupon = None
            cart.save(update_fields=["restaurant", "coupon", "updated_at"])
        return cart

    @staticmethod
    @transaction.atomic
    def clear_cart(user) -> ShoppingCart:
        cart = CartService.get_or_create_cart(user)
        cart.items.all().delete()
        cart.restaurant = None
        cart.coupon = None
        cart.delivery_instructions = ""
        cart.save()
        return cart

    @staticmethod
    def apply_coupon(user, code: str) -> dict:
        cart = CartService.get_or_create_cart(user)
        if not cart.items.exists() or not cart.restaurant:
            raise BusinessRuleViolation("Add items to your cart before applying a coupon.")
        summary = CartService.get_summary(user)
        coupon, _ = CouponService.validate_and_calculate(code, user, cart.restaurant, Decimal(summary["subtotal"]))
        cart.coupon = coupon
        cart.save(update_fields=["coupon", "updated_at"])
        return CartService.get_summary(user)

    @staticmethod
    def remove_coupon(user) -> dict:
        cart = CartService.get_or_create_cart(user)
        cart.coupon = None
        cart.save(update_fields=["coupon", "updated_at"])
        return CartService.get_summary(user)

    @staticmethod
    def get_summary(user) -> dict:
        cart = (
            ShoppingCart.objects.select_related("restaurant", "coupon")
            .prefetch_related("items__food_item")
            .filter(user=user)
            .first()
        )
        if not cart or not cart.items.exists():
            return {
                "id": str(cart.id) if cart else None,
                "restaurant": None,
                "items": [],
                "item_count": 0,
                "subtotal": "0.00",
                "discount_amount": "0.00",
                "delivery_fee": "0.00",
                "tax_amount": "0.00",
                "grand_total": "0.00",
                "coupon_code": None,
            }

        items = list(cart.items.all())
        subtotal = sum((item.line_total for item in items), Decimal("0.00")).quantize(Decimal("0.01"))
        discount_amount = Decimal("0.00")
        coupon_code = None

        if cart.coupon:
            try:
                _, discount_amount = CouponService.validate_and_calculate(
                    cart.coupon.code, user, cart.restaurant, subtotal
                )
                coupon_code = cart.coupon.code
            except BusinessRuleViolation:
                cart.coupon = None
                cart.save(update_fields=["coupon", "updated_at"])

        delivery_fee = cart.restaurant.delivery_fee if cart.restaurant else Decimal("0.00")
        active_sub = (
            CustomerSubscription.objects.select_related("plan")
            .filter(
                user=user,
                status=CustomerSubscription.Status.ACTIVE,
                expires_at__gt=timezone.now(),
            )
            .first()
        )
        if active_sub and subtotal >= active_sub.plan.free_delivery_min_order:
            delivery_fee = Decimal("0.00")

        taxable = max(subtotal - discount_amount, Decimal("0.00"))
        tax_amount = (taxable * CartService.TAX_RATE).quantize(Decimal("0.01"))
        grand_total = (taxable + delivery_fee + tax_amount).quantize(Decimal("0.01"))

        return {
            "id": str(cart.id),
            "restaurant": {
                "id": str(cart.restaurant.id),
                "name": cart.restaurant.name,
                "min_order_amount": str(cart.restaurant.min_order_amount),
            }
            if cart.restaurant
            else None,
            "items": [
                {
                    "id": str(i.id),
                    "food_item_id": str(i.food_item.id),
                    "food_item_name": i.food_item.name,
                    "image_url": i.food_item.image_url,
                    "quantity": i.quantity,
                    "unit_price": str(i.unit_price),
                    "customization_price": str(i.customization_price),
                    "selected_options": i.selected_options,
                    "special_instructions": i.special_instructions,
                    "line_total": str(i.line_total.quantize(Decimal("0.01"))),
                }
                for i in items
            ],
            "item_count": sum(i.quantity for i in items),
            "subtotal": str(subtotal),
            "discount_amount": str(discount_amount),
            "delivery_fee": str(delivery_fee),
            "tax_amount": str(tax_amount),
            "grand_total": str(grand_total),
            "coupon_code": coupon_code,
        }

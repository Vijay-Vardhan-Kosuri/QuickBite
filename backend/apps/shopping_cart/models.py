"""Persistent shopping cart and cart item models."""

from decimal import Decimal

from django.conf import settings
from django.db import models

from common.models import TimeStampedModel


class ShoppingCart(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart")
    restaurant = models.ForeignKey(
        "restaurants.Restaurant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="active_carts",
    )
    coupon = models.ForeignKey(
        "coupons.Coupon",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    delivery_instructions = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "qb_shopping_carts"


class CartItem(TimeStampedModel):
    cart = models.ForeignKey(ShoppingCart, on_delete=models.CASCADE, related_name="items")
    food_item = models.ForeignKey("food_items.FoodItem", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    selected_options = models.JSONField(default=list, blank=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    customization_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    special_instructions = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "qb_cart_items"
        ordering = ["created_at"]

    @property
    def line_total(self) -> Decimal:
        return (self.unit_price + self.customization_price) * self.quantity

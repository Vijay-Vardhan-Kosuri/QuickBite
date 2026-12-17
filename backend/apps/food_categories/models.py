from django.db import models

from common.models import SoftDeleteModel


class FoodCategory(SoftDeleteModel):
    """Category grouping food items within a restaurant/menu."""

    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="categories")
    menu = models.ForeignKey("menus.Menu", on_delete=models.SET_NULL, null=True, blank=True, related_name="categories")
    name = models.CharField(max_length=100, db_index=True)
    description = models.TextField(blank=True, default="")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "qb_food_categories"
        ordering = ["display_order", "name"]

    def __str__(self):
        return f"{self.restaurant.name} :: {self.name}"

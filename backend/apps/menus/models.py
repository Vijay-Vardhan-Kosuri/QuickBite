from django.db import models

from common.models import SoftDeleteModel


class Menu(SoftDeleteModel):
    """Restaurant or branch-specific menu (e.g., All Day, Breakfast, Lunch)."""

    restaurant = models.ForeignKey("restaurants.Restaurant", on_delete=models.CASCADE, related_name="menus")
    branch = models.ForeignKey(
        "restaurant_branches.RestaurantBranch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="menus",
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    available_from = models.TimeField(null=True, blank=True)
    available_until = models.TimeField(null=True, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "qb_menus"
        ordering = ["display_order", "name"]

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"

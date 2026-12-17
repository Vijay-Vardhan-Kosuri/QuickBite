from decimal import Decimal

import pytest

from apps.inventory.models import InventoryItem
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_inventory_cannot_go_negative(make_user, auth_client):
    owner = make_user("inv2@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Inv Rest 2", "cuisine_type": "Indian", "phone": "+919900001210", "email": "inv2@qb.local"}
    )
    inv = InventoryItem.objects.create(
        restaurant=rest, ingredient_name="Saffron", sku="SAF-1", current_stock=Decimal("2.000")
    )
    res = auth_client(owner).post(
        f"/api/v1/inventory/items/{inv.id}/adjust/",
        {"transaction_type": "WASTE", "quantity_delta": "-5.000"},
        format="json",
    )
    assert res.status_code == 422

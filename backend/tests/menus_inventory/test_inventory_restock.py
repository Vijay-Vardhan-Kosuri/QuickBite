from decimal import Decimal

import pytest

from apps.inventory.models import InventoryItem
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_inventory_restock_creates_transaction(make_user, auth_client):
    owner = make_user("inv1@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Inv Rest", "cuisine_type": "Indian", "phone": "+919900001209", "email": "inv1@qb.local"}
    )
    inv = InventoryItem.objects.create(
        restaurant=rest, ingredient_name="Rice", sku="RICE-1", current_stock=Decimal("10.000")
    )
    res = auth_client(owner).post(
        f"/api/v1/inventory/items/{inv.id}/adjust/",
        {"transaction_type": "RESTOCK", "quantity_delta": "15.000"},
        format="json",
    )
    assert res.status_code == 200
    assert Decimal(res.data["data"]["current_stock"]) == Decimal("25.000")

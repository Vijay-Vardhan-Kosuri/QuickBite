from decimal import Decimal

import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_update_cart_item_quantity(make_user, auth_client):
    cust = make_user("cc3@qb.local", "customer")
    item = FoodItemFactory(price=Decimal("100.00"))
    c = auth_client(cust)
    add = c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    cid = add.data["data"]["items"][0]["id"]
    upd = c.patch(f"/api/v1/cart/items/{cid}/", {"quantity": 3}, format="json")
    assert upd.status_code == 200
    assert upd.data["data"]["subtotal"] == "300.00"

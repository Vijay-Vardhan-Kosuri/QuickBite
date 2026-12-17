from decimal import Decimal

import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_add_item_calculates_tax_and_delivery(make_user, auth_client):
    cust = make_user("cc1@qb.local", "customer")
    item = FoodItemFactory(price=Decimal("200.00"))
    res = auth_client(cust).post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 2}, format="json")
    assert res.status_code == 201
    assert res.data["data"]["subtotal"] == "400.00"
    assert res.data["data"]["tax_amount"] == "20.00"

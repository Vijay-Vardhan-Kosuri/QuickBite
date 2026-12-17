from decimal import Decimal

import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_cod_checkout_transitions_to_placed(customer_with_address, auth_client):
    cust, addr = customer_with_address
    item = FoodItemFactory(price=Decimal("250.00"))
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    res = c.post("/api/v1/orders/checkout/", {"address_id": str(addr.id), "payment_method": "COD"}, format="json")
    assert res.status_code == 201
    assert res.data["data"]["status"] == "PLACED"

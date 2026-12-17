from decimal import Decimal

import pytest

from tests.factories import FoodItemFactory, RestaurantFactory


@pytest.mark.django_db
def test_checkout_below_restaurant_min_order_fails(customer_with_address, auth_client):
    cust, addr = customer_with_address
    rest = RestaurantFactory(min_order_amount=Decimal("500.00"))
    item = FoodItemFactory(restaurant=rest, price=Decimal("100.00"))
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    res = c.post("/api/v1/orders/checkout/", {"address_id": str(addr.id), "payment_method": "COD"}, format="json")
    assert res.status_code == 422

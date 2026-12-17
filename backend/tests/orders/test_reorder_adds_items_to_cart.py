from decimal import Decimal

import pytest

from apps.order_items.models import OrderItem
from apps.orders.models import Order
from tests.factories import FoodItemFactory, RestaurantFactory


@pytest.mark.django_db
def test_reorder_populates_cart(customer_with_address, auth_client):
    cust, _ = customer_with_address
    rest = RestaurantFactory()
    item = FoodItemFactory(restaurant=rest, price=Decimal("180.00"))
    order = Order.objects.create(order_number="QB-REO-1", customer=cust, restaurant=rest, status=Order.Status.DELIVERED)
    OrderItem.objects.create(
        order=order,
        food_item=item,
        food_item_name=item.name,
        quantity=2,
        unit_price=item.price,
        line_total=Decimal("360.00"),
    )
    res = auth_client(cust).post(f"/api/v1/orders/{order.id}/reorder/", {}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["item_count"] == 2

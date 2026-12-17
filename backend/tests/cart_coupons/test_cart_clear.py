import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_clear_cart_empties_items(make_user, auth_client):
    cust = make_user("cc4@qb.local", "customer")
    item = FoodItemFactory()
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    res = c.delete("/api/v1/cart/")
    assert res.status_code == 200
    assert res.data["data"]["item_count"] == 0

import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_cart_rejects_different_restaurant_unless_clear_flag(make_user, auth_client):
    cust = make_user("cc2@qb.local", "customer")
    i1 = FoodItemFactory()
    i2 = FoodItemFactory()
    c = auth_client(cust)
    c.post("/api/v1/cart/items/", {"food_item_id": str(i1.id), "quantity": 1}, format="json")
    res = c.post("/api/v1/cart/items/", {"food_item_id": str(i2.id), "quantity": 1}, format="json")
    assert res.status_code == 422

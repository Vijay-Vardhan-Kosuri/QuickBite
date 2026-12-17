import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_toggle_favorite_food_item(make_user, auth_client):
    cust = make_user("favi@qb.local", "customer")
    item = FoodItemFactory()
    res = auth_client(cust).post(
        "/api/v1/customers/favorites/food-items/toggle/", {"food_item_id": str(item.id)}, format="json"
    )
    assert res.status_code == 200
    assert res.data["data"]["favorited"] is True

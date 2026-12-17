import pytest

from tests.factories import FoodItemFactory, RestaurantFactory


@pytest.mark.django_db
def test_filter_food_items_by_dietary_type(api_client):
    rest = RestaurantFactory()
    FoodItemFactory(restaurant=rest, name="Veg Soup", dietary_type="VEG")
    FoodItemFactory(restaurant=rest, name="Chicken Wings", dietary_type="NON_VEG")
    res = api_client.get(f"/api/v1/food-items/?restaurant={rest.id}&dietary_type=VEG")
    assert res.status_code == 200
    assert all(i["dietary_type"] == "VEG" for i in res.data["results"])

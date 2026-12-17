import pytest

from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_unverified_restaurants_excluded_from_public_list(api_client):
    RestaurantFactory(name="Verified Spot", verification_status="VERIFIED")
    RestaurantFactory(name="Pending Spot", verification_status="PENDING")
    res = api_client.get("/api/v1/restaurants/")
    names = [r["name"] for r in res.data["results"]]
    assert "Verified Spot" in names
    assert "Pending Spot" not in names

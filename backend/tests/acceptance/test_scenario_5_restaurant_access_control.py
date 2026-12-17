"""Acceptance Scenario 5: Restaurant Owner Access Control & Cross-Tenant Isolation."""

import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
@pytest.mark.security
def test_scenario_5_restaurant_owner_isolation(make_user, auth_client):
    owner1 = make_user("sc5.o1@quickbite.local", "restaurant_owner")
    owner2 = make_user("sc5.o2@quickbite.local", "restaurant_owner")
    rest1 = RestaurantService.create_restaurant(
        owner1, {"name": "Owner1 Kitchen", "cuisine_type": "Indian", "phone": "+919900000001", "email": "o1@qb.local"}
    )
    rest2 = RestaurantService.create_restaurant(
        owner2, {"name": "Owner2 Kitchen", "cuisine_type": "Italian", "phone": "+919900000002", "email": "o2@qb.local"}
    )

    c1 = auth_client(owner1)
    # Can manage own menu
    own_cat = c1.post("/api/v1/food-categories/", {"restaurant": str(rest1.id), "name": "Starters"}, format="json")
    assert own_cat.status_code == 201

    # Cannot manage owner2's menu or employees
    forbidden_cat = c1.post("/api/v1/food-categories/", {"restaurant": str(rest2.id), "name": "Hacked"}, format="json")
    assert forbidden_cat.status_code == 403

    forbidden_emp = c1.get(f"/api/v1/restaurants/{rest2.id}/employees/")
    assert forbidden_emp.status_code in (403, 404)

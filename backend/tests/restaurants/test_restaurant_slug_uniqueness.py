import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_duplicate_names_generate_unique_slugs(make_user):
    owner = make_user("ro2@qb.local", "restaurant_owner")
    r1 = RestaurantService.create_restaurant(
        owner, {"name": "Same Name", "cuisine_type": "Indian", "phone": "+919900001101", "email": "s1@qb.local"}
    )
    r2 = RestaurantService.create_restaurant(
        owner, {"name": "Same Name", "cuisine_type": "Indian", "phone": "+919900001102", "email": "s2@qb.local"}
    )
    assert r1.slug != r2.slug

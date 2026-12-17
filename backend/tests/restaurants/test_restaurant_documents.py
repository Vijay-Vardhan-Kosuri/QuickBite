import pytest

from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_submit_restaurant_document(make_user, auth_client):
    owner = make_user("ro8@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Doc Rest", "cuisine_type": "Indian", "phone": "+919900001108", "email": "dr@qb.local"}
    )
    res = auth_client(owner).post(
        f"/api/v1/restaurants/{rest.id}/documents/",
        {"doc_type": "FSSAI", "document_number": "FSSAI-998877"},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["data"]["doc_type"] == "FSSAI"

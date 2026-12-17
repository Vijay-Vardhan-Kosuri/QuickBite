import pytest

from apps.authorization.services import RBACService
from apps.restaurants.services import RestaurantService


@pytest.mark.django_db
def test_add_employee_assigns_scoped_role(make_user, auth_client):
    owner = make_user("ro7@qb.local", "restaurant_owner")
    rest = RestaurantService.create_restaurant(
        owner, {"name": "Staffed Rest", "cuisine_type": "Indian", "phone": "+919900001107", "email": "sr@qb.local"}
    )
    res = auth_client(owner).post(
        f"/api/v1/restaurants/{rest.id}/employees/add/",
        {"email": "chef.new@qb.local", "full_name": "Chef New", "role_slug": "kitchen_staff"},
        format="json",
    )
    assert res.status_code == 201
    from apps.accounts.models import User

    chef = User.objects.get(email="chef.new@qb.local")
    assert RBACService.has_permission(chef, "kitchen.view", restaurant_id=rest.id) is True

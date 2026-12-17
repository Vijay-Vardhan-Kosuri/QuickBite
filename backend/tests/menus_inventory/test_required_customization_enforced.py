from decimal import Decimal

import pytest

from apps.food_customization.models import CustomizationGroup, CustomizationOption
from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_adding_item_without_required_customization_fails(make_user, auth_client):
    cust = make_user("m8@qb.local", "customer")
    item = FoodItemFactory(price=Decimal("200.00"))
    grp = CustomizationGroup.objects.create(
        food_item=item, name="Size", selection_type="SINGLE", is_required=True, min_selections=1
    )
    CustomizationOption.objects.create(group=grp, name="Medium", additional_price=Decimal("0.00"))
    res = auth_client(cust).post("/api/v1/cart/items/", {"food_item_id": str(item.id), "quantity": 1}, format="json")
    assert res.status_code == 422

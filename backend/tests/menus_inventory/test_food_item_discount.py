from decimal import Decimal

import pytest

from tests.factories import FoodItemFactory


@pytest.mark.django_db
def test_discounted_price_used_as_effective_price():
    item = FoodItemFactory(price=Decimal("300.00"), discounted_price=Decimal("240.00"))
    assert item.effective_price == Decimal("240.00")

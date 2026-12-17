from decimal import Decimal

import pytest

from apps.commissions.models import Commission
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_finance_generates_and_pays_settlement(make_user, auth_client, customer_with_address):
    cust, _ = customer_with_address
    fin = make_user("fin.stl@qb.local", "finance_manager")
    rest = RestaurantFactory()
    order = Order.objects.create(
        order_number="QB-STL-1",
        customer=cust,
        restaurant=rest,
        status=Order.Status.DELIVERED,
        subtotal=Decimal("500.00"),
        grand_total=Decimal("525.00"),
    )
    Commission.objects.create(
        order=order,
        restaurant=rest,
        gross_amount=Decimal("500.00"),
        commission_rate=Decimal("15.00"),
        commission_amount=Decimal("75.00"),
        net_restaurant_amount=Decimal("425.00"),
    )
    c = auth_client(fin)
    gen = c.post("/api/v1/settlements/generate/", {"restaurant_id": str(rest.id)}, format="json")
    assert gen.status_code == 201
    assert gen.data["data"]["net_payout_amount"] == "425.00"
    paid = c.post(f"/api/v1/settlements/{gen.data['data']['id']}/mark-paid/", {}, format="json")
    assert paid.status_code == 200
    assert paid.data["data"]["status"] == "PAID"

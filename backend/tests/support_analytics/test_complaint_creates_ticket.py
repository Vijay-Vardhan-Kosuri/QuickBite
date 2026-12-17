import pytest

from apps.customer_support.models import SupportTicket
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
def test_filing_complaint_creates_linked_support_ticket(customer_with_address, auth_client):
    cust, _ = customer_with_address
    order = Order.objects.create(
        order_number="QB-CMP-1", customer=cust, restaurant=RestaurantFactory(), status=Order.Status.DELIVERED
    )
    res = auth_client(cust).post(
        "/api/v1/complaints/",
        {"order": str(order.id), "category": "LATE_DELIVERY", "description": "Arrived 40 mins late"},
        format="json",
    )
    assert res.status_code == 201
    assert SupportTicket.objects.filter(order=order).exists()

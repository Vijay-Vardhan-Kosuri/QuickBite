"""Acceptance Scenario 3: Delivery Assignment, Tracking & Completion."""

from decimal import Decimal

import pytest

from apps.delivery_partners.models import DeliveryPartnerProfile
from apps.orders.models import Order
from tests.factories import RestaurantFactory


@pytest.mark.django_db
@pytest.mark.integration
def test_scenario_3_delivery_management_and_tracking(make_user, auth_client, customer_with_address):
    cust, addr = customer_with_address
    dm = make_user("sc3.dm@quickbite.local", "delivery_manager")
    dp_user = make_user("sc3.dp@quickbite.local", "delivery_partner")
    dp_profile = DeliveryPartnerProfile.objects.create(
        user=dp_user,
        verification_status=DeliveryPartnerProfile.VerificationStatus.VERIFIED,
        is_online=True,
    )

    rest = RestaurantFactory()
    order = Order.objects.create(
        order_number="QB-SC3-001",
        customer=cust,
        restaurant=rest,
        delivery_address=addr,
        status=Order.Status.READY_FOR_PICKUP,
        grand_total=Decimal("300.00"),
    )

    dm_client = auth_client(dm)
    assign_res = dm_client.post(
        "/api/v1/deliveries/assignments/assign/",
        {"order_id": str(order.id), "partner_id": str(dp_profile.id)},
        format="json",
    )
    assert assign_res.status_code == 201
    assign_id = assign_res.data["data"]["id"]

    dp_client = auth_client(dp_user)
    assert (
        dp_client.post(
            f"/api/v1/deliveries/assignments/{assign_id}/respond/", {"accept": True}, format="json"
        ).status_code
        == 200
    )
    assert dp_client.post(f"/api/v1/deliveries/assignments/{assign_id}/pickup/", {}, format="json").status_code == 200
    assert (
        dp_client.post(f"/api/v1/deliveries/assignments/{assign_id}/out-for-delivery/", {}, format="json").status_code
        == 200
    )

    loc_res = dp_client.post(
        "/api/v1/tracking/update-location/",
        {
            "order_id": str(order.id),
            "latitude": "12.971600",
            "longitude": "77.594600",
            "eta_minutes": 8,
            "is_simulated_dev_mode": True,
        },
        format="json",
    )
    assert loc_res.status_code == 201

    cust_client = auth_client(cust)
    trk_res = cust_client.get(f"/api/v1/tracking/order/{order.id}/")
    assert trk_res.status_code == 200
    assert trk_res.data["data"]["latest_location"]["eta_minutes"] == 8

    comp_res = dp_client.post(f"/api/v1/deliveries/assignments/{assign_id}/complete/", {}, format="json")
    assert comp_res.status_code == 200
    order.refresh_from_db()
    assert order.status == Order.Status.DELIVERED

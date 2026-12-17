"""Acceptance Scenario 7: Customer Support & Complaint Resolution."""

import pytest


@pytest.mark.django_db
@pytest.mark.integration
def test_scenario_7_customer_support_workflow(make_user, auth_client):
    cust = make_user("sc7.cust@quickbite.local", "customer")
    agent = make_user("sc7.agent@quickbite.local", "customer_support_agent")

    c_client = auth_client(cust)
    t_res = c_client.post(
        "/api/v1/support/tickets/",
        {"subject": "Missing item", "description": "Garlic naan was missing from bag."},
        format="json",
    )
    assert t_res.status_code == 201
    ticket_id = t_res.data["data"]["id"]

    a_client = auth_client(agent)
    assert a_client.post(f"/api/v1/support/tickets/{ticket_id}/assign/", {}, format="json").status_code == 200
    assert (
        a_client.post(
            f"/api/v1/support/tickets/{ticket_id}/notes/",
            {"content": "Called restaurant to confirm.", "is_internal": True},
            format="json",
        ).status_code
        == 201
    )

    res_res = a_client.post(
        f"/api/v1/support/tickets/{ticket_id}/resolve/",
        {"resolution_summary": "Issued Rs.95 voucher."},
        format="json",
    )
    assert res_res.status_code == 200
    assert res_res.data["data"]["status"] == "RESOLVED"

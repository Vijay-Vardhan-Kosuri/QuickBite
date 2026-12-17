import pytest

from apps.customer_support.models import SupportTicket


@pytest.mark.django_db
def test_support_agent_escalates_ticket(make_user, auth_client):
    cust = make_user("sc.e@qb.local", "customer")
    agent = make_user("sa.e@qb.local", "customer_support_agent")
    t = SupportTicket.objects.create(
        ticket_number="TKT-ESC-1", customer=cust, subject="Double charge", description="Charged twice"
    )
    res = auth_client(agent).post(f"/api/v1/support/tickets/{t.id}/escalate/", {}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["status"] == "ESCALATED"
    assert res.data["data"]["priority"] == "URGENT"

import pytest

from apps.notifications.services import NotificationService


@pytest.mark.django_db
def test_notification_mark_read(make_user, auth_client):
    cust = make_user("not1@qb.local", "customer")
    n = NotificationService.create_notification(cust, "Hello", "Test body")
    res = auth_client(cust).post(f"/api/v1/notifications/{n.id}/read/", {}, format="json")
    assert res.status_code == 200
    assert res.data["data"]["is_read"] is True

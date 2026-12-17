import pytest


@pytest.mark.django_db
def test_auditor_can_read_audit_but_cannot_modify_restaurants(make_user, auth_client):
    auditor = make_user("aud@qb.local", "auditor")
    c = auth_client(auditor)
    assert c.get("/api/v1/audit-logs/").status_code == 200
    assert (
        c.post(
            "/api/v1/restaurants/",
            {"name": "X", "cuisine_type": "Y", "phone": "+919900000000", "email": "x@y.com"},
            format="json",
        ).status_code
        == 403
    )

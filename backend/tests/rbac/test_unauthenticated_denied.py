import pytest


@pytest.mark.django_db
def test_protected_rbac_endpoints_reject_anon(api_client):
    assert api_client.get("/api/v1/rbac/roles/").status_code == 401
    assert api_client.get("/api/v1/audit-logs/").status_code == 401

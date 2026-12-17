"""Acceptance Scenario 6: Super Admin RBAC Management & Audit Logs."""

import pytest

from apps.authorization.models import Role


@pytest.mark.django_db
@pytest.mark.security
def test_scenario_6_super_admin_rbac_and_audit(make_user, auth_client):
    sa = make_user("sc6.sa@quickbite.local", "super_admin", is_superuser=True)
    target = make_user("sc6.user@quickbite.local", "customer")
    client = auth_client(sa)

    role_res = client.post(
        "/api/v1/rbac/roles/",
        {
            "name": "Regional Ops Lead",
            "slug": "regional_ops_lead",
            "hierarchy_level": 25,
            "permissions": ["order.read", "report.read"],
        },
        format="json",
    )
    assert role_res.status_code == 201
    role_id = role_res.data["data"]["id"]

    assign_res = client.post(
        "/api/v1/rbac/user-roles/assign/",
        {"user_id": str(target.id), "role_id": role_id, "reason": "Promoted"},
        format="json",
    )
    assert assign_res.status_code == 201

    audit_res = client.get("/api/v1/rbac/audit/")
    assert audit_res.status_code == 200
    assert audit_res.data["count"] >= 2
    assert Role.objects.filter(slug="regional_ops_lead").exists()

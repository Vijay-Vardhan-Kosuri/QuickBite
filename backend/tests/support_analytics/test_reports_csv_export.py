import pytest


@pytest.mark.django_db
def test_orders_csv_export_returns_csv(make_user, auth_client):
    pa = make_user("pa.csv@qb.local", "platform_admin")
    res = auth_client(pa).get("/api/v1/reports/orders/export/")
    assert res.status_code == 200
    assert "text/csv" in res["Content-Type"]

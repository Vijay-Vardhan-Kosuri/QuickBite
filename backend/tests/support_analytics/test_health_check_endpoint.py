import pytest


@pytest.mark.django_db
def test_health_check_returns_200(api_client):
    res = api_client.get("/health/")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

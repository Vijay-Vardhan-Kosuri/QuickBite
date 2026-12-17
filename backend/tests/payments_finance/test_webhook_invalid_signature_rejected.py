import json

import pytest


@pytest.mark.django_db
def test_invalid_webhook_signature_rejected(api_client):
    body = json.dumps({"gateway_transaction_id": "SBX-NONE", "status": "SUCCESS"}).encode("utf-8")
    res = api_client.post(
        "/api/v1/payments/webhook/", data=body, content_type="application/json", HTTP_X_QUICKBITE_SIGNATURE="bad-sig"
    )
    assert res.status_code == 422

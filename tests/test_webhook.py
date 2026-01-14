import hmac
import hashlib
from app.config import config

def test_webhook_signature_valid(client):
    body = b'{"event": "test"}'
    signature = hmac.new(
        config.WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Signature": signature}
    )
    assert response.status_code == 200

def test_webhook_signature_invalid(client):
    body = b'{"event": "test"}'
    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Signature": "invalid_signature"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid signature"

def test_webhook_signature_missing(client):
    body = b'{"event": "test"}'
    response = client.post(
        "/webhook",
        content=body
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Missing signature"

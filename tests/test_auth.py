def test_auth_success(client, valid_headers):
    # We need a file for /analyze
    files = {"file": ("test.png", b"fakecontent", "image/png")}
    response = client.post("/analyze", headers=valid_headers, files=files)
    # 200 means auth passed (other errors might occur but 401 is what we check)
    assert response.status_code != 401

def test_auth_failure_missing_header(client):
    files = {"file": ("test.png", b"fakecontent", "image/png")}
    response = client.post("/analyze", files=files)
    assert response.status_code == 422 # Missing header usually 422 in FastAPI default, or 401 if we handle it manually.
    # Depends uses Header(...), which raises RequestValidationError (422) if missing.
    # Let's check detail
    assert response.json()["detail"][0]["type"] == "missing"

def test_auth_failure_invalid_key(client):
    files = {"file": ("test.png", b"fakecontent", "image/png")}
    response = client.post("/analyze", headers={"X-API-Key": "invalid"}, files=files)
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API Key"

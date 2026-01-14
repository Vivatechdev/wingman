import time
import pytest

# We might need to mock the limiter or just hit it enough times.
# Default config: 5/minute per user.

def test_rate_limit_per_user(client, valid_headers):
    files = {"file": ("test.png", b"fakecontent", "image/png")}

    # Reset limiter storage if possible, but hard with TestClient sharing app state.
    # We can rely on the fact that this test runs in isolation or assume fresh state.

    # 5 allowed
    for _ in range(5):
        response = client.post("/analyze", headers=valid_headers, files=files)
        if response.status_code == 429:
             # Already hit limit from previous tests?
             break
        assert response.status_code == 200 or response.status_code == 500 # 500 is okay (analysis might fail) but not 429

    # 6th should fail
    response = client.post("/analyze", headers=valid_headers, files=files)
    assert response.status_code == 429
    assert "Rate limit exceeded" in response.text

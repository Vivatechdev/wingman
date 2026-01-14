import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import config

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def valid_api_key():
    return "user1_key"

@pytest.fixture
def valid_headers(valid_api_key):
    return {"X-API-Key": valid_api_key}

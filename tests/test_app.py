import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base, get_db
from app.models import User, Plan, DailyUsage
from datetime import date
import os

# Setup in-memory DB for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture
def mock_stripe():
    with patch("app.routers.billing.create_customer") as mock_create_customer, \
         patch("app.routers.billing.create_checkout_session") as mock_create_checkout, \
         patch("app.routers.billing.create_portal_session") as mock_create_portal:

        mock_create_customer.return_value.id = "cus_test"
        mock_create_checkout.return_value.url = "http://test-checkout"
        mock_create_portal.return_value.url = "http://test-portal"
        yield {
            "create_customer": mock_create_customer,
            "create_checkout": mock_create_checkout,
            "create_portal": mock_create_portal
        }

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("STRIPE_PRICE_ID", "price_test")
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
    monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_test")

def test_use_feature_limit(mock_env):
    # Test Free plan limit
    email = "free@example.com"

    # Use 1
    response = client.post(f"/v1/feature/use?user_email={email}")
    assert response.status_code == 200
    assert response.json()["usage_today"] == 1

    # Use 2
    response = client.post(f"/v1/feature/use?user_email={email}")
    assert response.status_code == 200

    # Use 3
    response = client.post(f"/v1/feature/use?user_email={email}")
    assert response.status_code == 200

    # Use 4 (should fail)
    response = client.post(f"/v1/feature/use?user_email={email}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Daily limit exceeded for Free plan"

def test_checkout_flow(mock_stripe, mock_env):
    email = "upgrade@example.com"

    # Call checkout
    response = client.post(f"/v1/billing/checkout?user_email={email}")
    assert response.status_code == 200
    assert response.json()["checkout_url"] == "http://test-checkout"

    # Verify call args
    call_kwargs = mock_stripe["create_checkout"].call_args.kwargs
    assert call_kwargs["success_url"] == "http://localhost:8000/success"
    assert call_kwargs["cancel_url"] == "http://localhost:8000/cancel"

    # Check if user was created and has stripe_customer_id
    db = TestingSessionLocal()
    user = db.query(User).filter(User.email == email).first()
    assert user is not None
    assert user.stripe_customer_id == "cus_test"
    db.close()

def test_pro_plan_no_limit(mock_env):
    email = "pro@example.com"

    # Manually set user to PRO
    db = TestingSessionLocal()
    user = User(email=email, plan=Plan.PRO)
    db.add(user)
    db.commit()
    db.close()

    # Use 4 times
    for i in range(4):
        response = client.post(f"/v1/feature/use?user_email={email}")
        assert response.status_code == 200

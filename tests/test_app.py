from fastapi.testclient import TestClient
from src import models, database
# Import app after patching database.SessionLocal ideally, but app imports models/database too.
# We can import app, but we need to patch database.SessionLocal before the background task runs.
import os
import shutil
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup test DB
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Monkey patch the SessionLocal in database module so background tasks use the test DB
database.SessionLocal = TestingSessionLocal

from src.main import app, get_db

models.Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def teardown_module(module):
    if os.path.exists("./test.db"):
        os.remove("./test.db")
    if os.path.exists("uploads"):
        # Clean up uploaded files created during tests
        for filename in os.listdir("uploads"):
            if filename.endswith(".jpg"): # Assuming test files are jpg
                os.remove(os.path.join("uploads", filename))

def test_analysis_flow():
    # 1. Upload 2 images
    files = [
        ('files', ('test1.jpg', b'fake content 1', 'image/jpeg')),
        ('files', ('test2.jpg', b'fake content 2', 'image/jpeg'))
    ]
    response = client.post("/v1/analysis", files=files, headers={"X-User-ID": "1"})
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["status"] == "processing"
    analysis_id = data["id"]

    # 2. Check status (initially processing)
    # The TestClient waits for background tasks to complete.
    # Since mock task sleeps 5s, the client.post call should have taken > 5s.

    response = client.get(f"/v1/analysis/{analysis_id}")
    assert response.status_code == 200
    data = response.json()

    # Check that mock results are present
    assert data["status"] == "completed"
    assert "extracted_chat_json" in data
    assert data["extracted_chat_json"] is not None
    assert "ai_output_json" in data
    assert len(data["image_paths"]) == 2

def test_quota_enforcement():
    # User 2
    files = [('files', ('test.jpg', b'content', 'image/jpeg'))]
    headers = {"X-User-ID": "2"}

    # 1st request
    resp = client.post("/v1/analysis", files=files, headers=headers)
    assert resp.status_code == 200

    # 2nd request
    resp = client.post("/v1/analysis", files=files, headers=headers)
    assert resp.status_code == 200

    # 3rd request
    resp = client.post("/v1/analysis", files=files, headers=headers)
    assert resp.status_code == 200

    # 4th request -> Should fail
    resp = client.post("/v1/analysis", files=files, headers=headers)
    assert resp.status_code == 429
    assert "quota exceeded" in resp.json()["detail"]

def test_upload_limits():
    # 0 images
    resp = client.post("/v1/analysis", headers={"X-User-ID": "3"})
    assert resp.status_code == 422

    # 6 images
    files = [('files', (f'test{i}.jpg', b'content', 'image/jpeg')) for i in range(6)]
    resp = client.post("/v1/analysis", files=files, headers={"X-User-ID": "3"})
    assert resp.status_code == 400
    assert "Must upload between 1 and 5 images" in resp.json()["detail"]

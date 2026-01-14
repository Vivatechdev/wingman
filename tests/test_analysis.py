from unittest.mock import patch, MagicMock, AsyncMock
from app.config import config
import os
import asyncio

def test_file_upload_type_limit(client, valid_headers):
    files = {"file": ("test.txt", b"text content", "text/plain")}
    response = client.post("/analyze", headers=valid_headers, files=files)
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid file type"

def test_file_upload_size_limit(client, valid_headers):
    # Mock config size to be small
    with patch("app.main.config.MAX_UPLOAD_SIZE", 10):
        files = {"file": ("test.png", b"123456789012345", "image/png")}
        response = client.post("/analyze", headers=valid_headers, files=files)
        assert response.status_code == 413
        assert response.json()["detail"] == "File too large"

def test_data_retention_auto_delete(client, valid_headers):
    # Mock StorageService to track calls
    with patch("app.main.storage_service") as mock_storage:
        # save_file is async
        mock_storage.save_file = AsyncMock(return_value="uploads/mock_file.png")
        # delete_file is async
        mock_storage.delete_file = AsyncMock()

        # Ensure STORE_RAW_IMAGES is False
        with patch("app.main.config.STORE_RAW_IMAGES", False):
            files = {"file": ("test.png", b"content", "image/png")}
            response = client.post("/analyze", headers=valid_headers, files=files)

            assert response.status_code == 200

            # Verify delete_file was scheduled/called
            mock_storage.delete_file.assert_called_with("uploads/mock_file.png")

def test_data_retention_keep_images(client, valid_headers):
    with patch("app.main.storage_service") as mock_storage:
        mock_storage.save_file = AsyncMock(return_value="uploads/mock_file.png")
        mock_storage.delete_file = AsyncMock()

        # Ensure STORE_RAW_IMAGES is True
        with patch("app.main.config.STORE_RAW_IMAGES", True):
            files = {"file": ("test.png", b"content", "image/png")}
            response = client.post("/analyze", headers=valid_headers, files=files)

            assert response.status_code == 200

            # delete_file should NOT be called
            mock_storage.delete_file.assert_not_called()

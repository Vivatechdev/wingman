import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import MagicMock, patch
from vision_ocr import VisionOCR

def test_detect_text_calls_client():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.error.message = None
    mock_client.text_detection.return_value = mock_response

    ocr = VisionOCR(client=mock_client)

    # Test with bytes
    content = b"fake_image_content"
    result = ocr.detect_text(content)

    assert result == mock_response
    mock_client.text_detection.assert_called_once()
    args, kwargs = mock_client.text_detection.call_args
    assert kwargs['image'].content == content

def test_detect_text_file_path():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.error.message = None
    mock_client.text_detection.return_value = mock_response

    ocr = VisionOCR(client=mock_client)

    with patch('io.open', new=MagicMock()) as mock_open:
        mock_file = MagicMock()
        mock_file.read.return_value = b"file_content"
        mock_open.return_value.__enter__.return_value = mock_file

        result = ocr.detect_text("dummy.jpg")

        assert result == mock_response
        mock_client.text_detection.assert_called_once()
        args, kwargs = mock_client.text_detection.call_args
        assert kwargs['image'].content == b"file_content"

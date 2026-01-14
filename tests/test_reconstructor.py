import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import MagicMock
from chat_reconstructor import ChatReconstructor

def create_mock_block(text, min_x, max_x, min_y, max_y):
    # Mock structure: block -> paragraphs -> words -> symbols
    block = MagicMock()

    # Bounding box
    v1 = MagicMock(x=min_x, y=min_y)
    v2 = MagicMock(x=max_x, y=min_y)
    v3 = MagicMock(x=max_x, y=max_y)
    v4 = MagicMock(x=min_x, y=max_y)
    block.bounding_box.vertices = [v1, v2, v3, v4]

    paragraph = MagicMock()
    word = MagicMock()
    symbol = MagicMock()
    symbol.text = text

    word.symbols = [symbol]
    paragraph.words = [word]
    block.paragraphs = [paragraph]

    return block

def test_reconstruct_chat():
    reconstructor = ChatReconstructor()

    # Mock Response
    response = MagicMock()
    page = MagicMock()
    page.width = 1000
    page.height = 1000

    # Block 1: Left (Them), Top
    b1 = create_mock_block("Hi there", 10, 200, 10, 50)

    # Block 2: Right (Me), Middle
    b2 = create_mock_block("Hello! 10:00", 600, 900, 60, 100)

    # Block 3: Left (Them), Bottom
    b3 = create_mock_block("How are you?", 10, 250, 110, 150)

    page.blocks = [b2, b1, b3] # Mixed order
    response.full_text_annotation.pages = [page]

    messages = reconstructor.process(response)

    assert len(messages) == 3

    # b1 should be first (min_y=10)
    assert messages[0]['text'] == "Hi there"
    assert messages[0]['speaker'] == "Them"

    # b2 should be second (min_y=60)
    assert messages[1]['text'] == "Hello! 10:00"
    assert messages[1]['speaker'] == "Me"
    assert messages[1]['timestamp'] == "10:00"

    # b3 should be third (min_y=110)
    assert messages[2]['text'] == "How are you?"
    assert messages[2]['speaker'] == "Them"

def test_reconstruct_empty_response():
    reconstructor = ChatReconstructor()
    response = MagicMock()
    response.full_text_annotation = None
    assert reconstructor.process(response) == []

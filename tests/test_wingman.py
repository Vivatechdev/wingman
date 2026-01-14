import pytest
from src.wingman import get_guidance
from src.schema import WingmanGuidance

def test_get_guidance_disengagement():
    context = "She said no and leave me alone"
    result = get_guidance(context)

    assert isinstance(result, WingmanGuidance)
    assert result.disengagement_recommended is True
    assert "disengage" in result.advice.lower()
    assert len(result.suggestions) > 0

def test_get_guidance_neutral():
    context = "Hi, how are you?"
    result = get_guidance(context)

    assert isinstance(result, WingmanGuidance)
    assert result.disengagement_recommended is False
    assert len(result.suggestions) > 0

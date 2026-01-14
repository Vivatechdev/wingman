from src.schema import WingmanGuidance
from src.prompts import WINGMAN_SYSTEM_PROMPT
import json

def get_guidance(conversation_context: str) -> WingmanGuidance:
    """
    Simulates the Wingman AI processing.
    In a real implementation, this would call an LLM with WINGMAN_SYSTEM_PROMPT.
    Here, we mock the logic based on simple keyword analysis to demonstrate the schema.
    """

    # Mock logic for demonstration
    lower_context = conversation_context.lower()

    if any(word in lower_context for word in ["stop", "leave me alone", "no", "busy", "go away"]):
        return WingmanGuidance(
            analysis="The other person seems uninterested or uncomfortable.",
            suggestions=["Okay, I understand. Take care.", "Got it. Have a good one."],
            advice="It's best to respect their wish for space and disengage calmly.",
            disengagement_recommended=True
        )

    return WingmanGuidance(
        analysis="The conversation seems neutral or positive. Keep it light and respectful.",
        suggestions=["That's interesting! Tell me more.", "How was your day?"],
        advice="Be genuine and listen to what they have to say.",
        disengagement_recommended=False
    )

if __name__ == "__main__":
    # Example usage
    sample_input = "She said she is busy and doesn't want to talk."
    guidance = get_guidance(sample_input)
    print(json.dumps(guidance.model_dump(), indent=2))

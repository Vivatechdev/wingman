from pydantic import BaseModel, Field
from typing import List, Optional

class WingmanGuidance(BaseModel):
    analysis: str = Field(..., description="Analysis of the current conversation state and emotional tone.")
    suggestions: List[str] = Field(..., description="A list of short, natural, and editable suggested responses.")
    advice: str = Field(..., description="Strategic advice on how to proceed, focusing on respect and boundaries.")
    disengagement_recommended: bool = Field(False, description="Whether calm disengagement is recommended based on signals of disinterest or discomfort.")

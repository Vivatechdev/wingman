from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any
import datetime

class AnalysisResponse(BaseModel):
    id: str
    status: str

    model_config = ConfigDict(from_attributes=True)

class AnalysisDetailResponse(AnalysisResponse):
    created_at: datetime.datetime
    image_paths: List[str]
    extracted_chat_json: Optional[List[Dict[str, Any]]] = None
    ai_output_json: Optional[Dict[str, Any]] = None

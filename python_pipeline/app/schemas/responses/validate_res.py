from pydantic import BaseModel
from typing import Optional

class ValidateResponse(BaseModel):
    status: str
    is_correct: bool
    confidence_score: float
    message: str
    summary_text: Optional[str] = None
    questions_text: Optional[str] = None

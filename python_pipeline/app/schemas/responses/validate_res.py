from pydantic import BaseModel

class ValidateResponse(BaseModel):
    status: str
    is_correct: bool
    confidence_score: float
    message: str

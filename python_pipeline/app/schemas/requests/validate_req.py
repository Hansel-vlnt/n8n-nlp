from pydantic import BaseModel

class ValidateRequest(BaseModel):
    summary_text: str
    user_answer_text: str

from pydantic import BaseModel

class SummarizeResponse(BaseModel):
    status: str
    message: str
    filename: str
    original_text_length: int
    summary_text_length: int
    summary_text: str

from pydantic import BaseModel
from typing import Union

class ValidateRequest(BaseModel):
    chat_id: Union[str, int]
    user_answer_text: str

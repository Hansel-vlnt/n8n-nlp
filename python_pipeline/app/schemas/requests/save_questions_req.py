from pydantic import BaseModel
from typing import Union

class SaveQuestionsRequest(BaseModel):
    chat_id: Union[str, int]
    questions_text: str

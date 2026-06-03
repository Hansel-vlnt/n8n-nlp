from pydantic import BaseModel

class FeedbackContextResponse(BaseModel):
    status: str
    summary_text: str
    questions_text: str
    wrong_question_num: str
    wrong_chosen_letter: str
    correct_letter: str
    wrong_option_text: str

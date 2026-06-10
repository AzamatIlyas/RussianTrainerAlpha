
from pydantic import BaseModel
from typing import List

class SAnswerSubmit(BaseModel):
    question_id: int
    answer_id: int

class SQuestionAnswer(BaseModel):
    answers: List[SAnswerSubmit]
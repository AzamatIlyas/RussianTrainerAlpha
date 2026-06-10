from pydantic import BaseModel
from typing import Optional

class SQuestionRequest(BaseModel):
    word_id: int
    question_text: str
    correct_answer: str 

class SQuestionUpdate(BaseModel):
    word_id: Optional[int] = None
    question_text: Optional[str] = None
    correct_answer: Optional[str] = None
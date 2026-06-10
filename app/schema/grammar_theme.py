from pydantic import BaseModel
from typing import Optional, List


class SGrammarQuestion(BaseModel):
    id: int
    theme_id: int
    question_text: str
    correct_answer: str
    wrong_answer1: str
    wrong_answer2: str
    wrong_answer3: str

    class Config:
        from_attributes = True


class SGrammarTheme(BaseModel):
    id: int
    title: str
    text_content: str
    parent_id: Optional[int] = None

    class Config:
        from_attributes = True


class SGrammarThemeDetail(SGrammarTheme):
    questions: Optional[List[SGrammarQuestion]] = None

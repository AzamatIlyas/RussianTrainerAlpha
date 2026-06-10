from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class STestRequest(BaseModel):
    title: str


class STestResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    level_id: Optional[int] = None
    question_count: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SAnswerOption(BaseModel):
    id: int
    text: str
    is_correct: bool


class STestQuestion(BaseModel):
    id: int
    question_text: str
    answers: List[SAnswerOption]


class STestProgressResponse(BaseModel):
    learned_since_last_test: int
    required: int
    ready: bool


class STestSubmitResponse(BaseModel):
    correct: int
    level: Optional[int] = None


class STestHistoryQuestion(STestQuestion):
    user_answer_id: Optional[int] = None


class STestHistoryResponse(BaseModel):
    test_id: int
    submitted_at: Optional[datetime] = None
    questions: List[STestHistoryQuestion]


class STestHistoryBulkRequest(BaseModel):
    test_ids: list[int]


class STestHistoryBulkResponse(BaseModel):
    items: List[STestHistoryResponse]

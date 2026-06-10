# app/schema/chat.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SChatRequest(BaseModel):
    message: str

class SChatResponse(BaseModel):
    user_message: str
    corrected_message: Optional[str] = None
    ai_response: str

class SChatHistoryItem(BaseModel):
    role: str
    content: str
    corrected: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
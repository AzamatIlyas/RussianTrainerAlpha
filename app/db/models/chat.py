
from app.db.db_config import Base
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id         = Column(Integer, primary_key=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=False)
    role       = Column(String, nullable=False)   
    content    = Column(Text, nullable=False)
    corrected  = Column(Text, nullable=True)      
    created_at = Column(DateTime, default=func.now())
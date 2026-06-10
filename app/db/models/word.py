from app.db.db_config import Base
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, func, DateTime, ForeignKey, Boolean
from datetime import datetime

class Word(Base):
    __tablename__ = "words"

    id = Column(Integer, primary_key=True)

    russian = Column(String, nullable=False)
    kazakh = Column(String, nullable=False)
    level_id = Column(ForeignKey("levels.id"))

    # relationships
    users = relationship("UserWord", back_populates="word")
    level = relationship("Level", lazy="selectin")


class UserWord(Base):
    __tablename__ = "user_words"

    user_id = Column(ForeignKey("users.id"), primary_key=True)
    word_id = Column(ForeignKey("words.id"), primary_key=True)

    learned = Column(Boolean, default=False)
    correct_answers = Column(Integer, default=0)
    learned_at = Column(DateTime, default=datetime.utcnow())

    # relationships
    user = relationship("User", back_populates="words")
    word = relationship("Word", back_populates="users")
    
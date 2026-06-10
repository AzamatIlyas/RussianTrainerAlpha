

from app.db.db_config import Base
from sqlalchemy import Boolean, Column, Integer, String, func, DateTime, ForeignKey
from sqlalchemy.orm import relationship

class Test(Base):
    __tablename__ = "tests"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    level_id = Column(ForeignKey("levels.id"), nullable=True)
    question_count = Column(Integer, default=10)
    created_at = Column(DateTime, default=func.now())

    # relationships
    level = relationship("Level")
    questions = relationship("Question", back_populates="test")






    
class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True)
    test_id = Column(ForeignKey("tests.id"), nullable=True)  # Optional: for pre-made questions
    word_id = Column(ForeignKey("words.id"), nullable=True)  # Optional: source word
    user_id = Column(ForeignKey("users.id"), nullable=True)  # Optional: for per-user dynamic questions
    question_text = Column(String, nullable=False)
    created_at = Column(DateTime, default=func.now())

    # relationships
    test = relationship("Test", back_populates="questions")
    word = relationship("Word")
    user = relationship("User")
    answers = relationship("Answer", back_populates="question")



class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True)
    question_id = Column(ForeignKey("questions.id"), nullable=False)
    answer_text = Column(String, nullable=False)
    is_correct = Column(Boolean, nullable=False)

    # relationships
    question = relationship("Question", back_populates="answers")





class TestResult(Base):
    __tablename__ = "test_results"

    id = Column(Integer, primary_key=True)

    user_id = Column(ForeignKey("users.id"))
    score = Column(Integer)
    total = Column(Integer)

    created_at = Column(DateTime, default=func.now())

    test_id = Column(ForeignKey("tests.id"))  
    test = relationship("Test")

    # relationships
    user = relationship("User", back_populates="tests")

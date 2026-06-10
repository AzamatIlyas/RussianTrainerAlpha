from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.db_config import Base


class GrammarTheme(Base):
    __tablename__ = "grammar_themes"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    text_content = Column(String)
    parent_id = Column(ForeignKey("grammar_themes.id"), nullable=True)


class GrammarQuestion(Base):
    __tablename__ = "grammar_questions"

    id = Column(Integer, primary_key=True)
    theme_id = Column(Integer)
    question_text = Column(String)
    correct_answer = Column(String)
    wrong_answer1 = Column(String)
    wrong_answer2 = Column(String)
    wrong_answer3 = Column(String)

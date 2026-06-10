from app.db.repo.grammar_theme import GrammarThemeDAO, GrammarQuestionDAO
from app.schema.grammar_theme import SGrammarTheme, SGrammarQuestion, SGrammarThemeDetail
from fastapi import HTTPException


class GrammarThemeService:

    @classmethod
    async def get_all_themes(cls) -> list[SGrammarTheme]:
        themes = await GrammarThemeDAO.get_all()
        return [SGrammarTheme.model_validate(theme) for theme in themes]

    @classmethod
    async def get_theme(cls, theme_id: int) -> SGrammarThemeDetail:
        theme = await GrammarThemeDAO.get_by_id(theme_id)
        if not theme:
            raise HTTPException(status_code=404, detail="Theme not found")
        
        questions = await GrammarQuestionDAO.get_by_theme_id(theme_id)
        theme_dict = {
            "id": theme.id,
            "title": theme.title,
            "text_content": theme.text_content,
            "parent_id": theme.parent_id,
            "questions": [SGrammarQuestion.model_validate(q) for q in questions]
        }
        return SGrammarThemeDetail.model_validate(theme_dict)

    @classmethod
    async def get_theme_questions(cls, theme_id: int) -> list[SGrammarQuestion]:
        theme = await GrammarThemeDAO.get_by_id(theme_id)
        if not theme:
            raise HTTPException(status_code=404, detail="Theme not found")
        questions = await GrammarQuestionDAO.get_by_theme_id(theme_id)
        return [SGrammarQuestion.model_validate(q) for q in questions]

    @classmethod
    async def create_theme(cls, title: str, text_content: str, parent_id: int | None = None) -> SGrammarTheme:
        theme = await GrammarThemeDAO.create(title=title, text_content=text_content, parent_id=parent_id)
        return SGrammarTheme.model_validate(theme)

    @classmethod
    async def create_question(cls, theme_id: int, question_text: str, correct_answer: str, 
                             wrong_answer1: str, wrong_answer2: str, wrong_answer3: str) -> SGrammarQuestion:
        question = await GrammarQuestionDAO.create(
            theme_id=theme_id,
            question_text=question_text,
            correct_answer=correct_answer,
            wrong_answer1=wrong_answer1,
            wrong_answer2=wrong_answer2,
            wrong_answer3=wrong_answer3
        )
        return SGrammarQuestion.model_validate(question)

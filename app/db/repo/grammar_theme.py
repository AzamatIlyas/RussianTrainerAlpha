
from app.db.repo.base import BaseDAO
from app.db.models.grammar_theme import GrammarTheme, GrammarQuestion
from sqlalchemy import select


class GrammarThemeDAO(BaseDAO):
    model = GrammarTheme


class GrammarQuestionDAO(BaseDAO):
    model = GrammarQuestion

    @classmethod
    async def get_by_theme_id(cls, theme_id: int):
        from app.db.db_config import async_session_maker
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.theme_id == theme_id)
            result = await session.execute(query)
            return result.scalars().all()
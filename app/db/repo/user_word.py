from app.db.repo.base import BaseDAO
from app.db.models.word import UserWord
from app.db.db_config import async_session_maker
from sqlalchemy import update, select, func

class UserWordDAO(BaseDAO):

    model = UserWord

    @classmethod
    async def update_user_word(cls, user_id: int, word_id: int, **kwargs):
        async with async_session_maker() as session:
            query = update(cls.model).where(cls.model.user_id == user_id, cls.model.word_id == word_id).values(**kwargs)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def get_learned_words_count(cls, user_id: int):
        async with async_session_maker() as session:
            query = select(func.count(UserWord)).where(cls.model.user_id == user_id, cls.model.learned == True)
            result = await session.execute(query)
            return result.scalar()
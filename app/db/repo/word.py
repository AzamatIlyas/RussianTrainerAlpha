from app.db.repo.base import BaseDAO
from app.db.models.word import UserWord, Word
from app.db.db_config import async_session_maker
from sqlalchemy import select, insert, func
from sqlalchemy.dialects.postgresql import insert as pg_insert
import random
from datetime import timezone

class WordDAO(BaseDAO):
    model = Word

    @classmethod
    async def get_user_word(cls, word_id: int, user_id: int, learned: bool = False) -> UserWord:
        async with async_session_maker() as session:
            query = (
                select(UserWord)
                .where(UserWord.user_id==user_id, UserWord.learned == learned, UserWord.word_id == word_id)
            )
            result = await session.execute(query)
            return result.scalars().first()

    @classmethod
    async def get_user_words(cls, user_id: int, learned: bool):
        async with async_session_maker() as session:
            query = (
                select(cls.model, UserWord)
                .join(UserWord, UserWord.word_id == cls.model.id)
                .where(UserWord.user_id==user_id, UserWord.learned == learned)
            )
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def count_user_words(cls, user_id: int, learned: bool) -> int:
        async with async_session_maker() as session:
            query = (
                select(func.count())
                .select_from(UserWord)
                .where(UserWord.user_id == user_id, UserWord.learned == learned)
            )
            result = await session.execute(query)
            return result.scalar() or 0

    @classmethod
    async def count_learned_since(cls, user_id: int, since=None) -> int:
        async with async_session_maker() as session:
            if since is not None and getattr(since, "tzinfo", None) is not None:
                since = since.astimezone(timezone.utc).replace(tzinfo=None)
            query = (
                select(func.count())
                .select_from(UserWord)
                .where(UserWord.user_id == user_id, UserWord.learned == True)
            )
            if since is not None:
                query = query.where(UserWord.learned_at > since)
            result = await session.execute(query)
            return result.scalar() or 0
        

    @classmethod
    async def add_user_word(cls, word_id: int, user_id: int):
        async with async_session_maker() as session:
            query = insert(UserWord).values(word_id=word_id, user_id=user_id, learned=False, correct_answers=0)
            await session.execute(query)
            await session.commit()


    @classmethod
    async def get_words_for_practice(cls, user_id: int):
        async with async_session_maker() as session:
            count_query = (
                select(func.count())
                .select_from(UserWord)
                .where(UserWord.user_id == user_id, UserWord.learned == False)
            )
            count_result = await session.execute(count_query)
            total = count_result.scalar() or 0

            limit = 10
            if total <= limit:
                offset = 0
            else:
                offset = random.randint(0, max(0, total - limit))

            query = (
                select(cls.model).join(UserWord, UserWord.word_id == Word.id)
                .where(UserWord.user_id == user_id, UserWord.learned == False)
                .order_by(Word.id)
                .offset(offset)
                .limit(limit)
            )
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def get_learned_words_since(cls, user_id: int, since=None, limit: int = 20):
        async with async_session_maker() as session:
            if since is not None and getattr(since, "tzinfo", None) is not None:
                since = since.astimezone(timezone.utc).replace(tzinfo=None)
            query = (
                select(cls.model)
                .join(UserWord, UserWord.word_id == cls.model.id)
                .where(UserWord.user_id == user_id, UserWord.learned == True)
            )
            if since is not None:
                query = query.where(UserWord.learned_at > since)
            query = query.order_by(UserWord.learned_at.asc()).limit(limit)
            result = await session.execute(query)
            return result.scalars().all()
        

    @classmethod
    async def get_words_by_level(cls, level_id): 
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.level_id == level_id)
            result = await session.execute(query)
            return result.scalars().all()
        

    @classmethod
    async def add_user_word_by_level(cls, values: list):
        async with async_session_maker() as session:
            if values:
                query = pg_insert(UserWord).values(values)
                query = query.on_conflict_do_nothing(index_elements=["user_id", "word_id"])
                await session.execute(query)
                await session.commit()


    # @classmethod
    # async def get_user_word_count(cls, user_id: int):
    #     async with async_session_maker() as session:
    #         query = select(func.count()).select_from(UserWord).where(UserWord.user_id == user_id)
    #         result = await session.execute(query)
    #         return await result.scalar()

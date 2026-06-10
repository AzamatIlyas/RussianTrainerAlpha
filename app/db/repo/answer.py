from app.db.repo.base import BaseDAO
from app.db.models.test import Answer
from app.db.db_config import async_session_maker
from sqlalchemy import select

class AnswerDAO(BaseDAO):
    model = Answer

    @classmethod
    async def get_question_answers(cls, question_id: int):
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.question_id==question_id)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def get_answers_by_question_ids(cls, question_ids: list[int]):
        if not question_ids:
            return []
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.question_id.in_(question_ids))
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def get_answers_by_question_ids_bulk(cls, question_ids: list[int]):
        if not question_ids: return []
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.question_id.in_(question_ids))
            result = await session.execute(query)
            return result.scalars().all()
        


from app.db.repo.base import BaseDAO
from app.db.models.test import Test, Question
from app.db.db_config import async_session_maker
from app.schema.test import STestRequest
from sqlalchemy import update, insert, select

class TestDAO(BaseDAO):

    model = Test

    @classmethod
    async def update_test(cls, test_id: int, data: STestRequest): 
        async with async_session_maker() as session:
            final_data = data.dict(exclude_unset=True)
            query = update(cls.model).where(cls.model.id == test_id).values(**final_data)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def add_questions_to_test(cls, test_id: int, questions: list):
        """Add multiple questions to test"""
        async with async_session_maker() as session:
            question_values = [
                {"test_id": test_id, "word_id": q.word_id, "question_text": q.question_text}
                for q in questions
            ]
            if question_values:
                query = insert(Question).values(question_values)
                await session.execute(query)
                await session.commit()

    @classmethod
    async def get_by_ids(cls, ids: list[int]):
        if not ids:
            return []
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.id.in_(ids))
            result = await session.execute(query)
            return result.scalars().all()

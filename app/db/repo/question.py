
from app.db.repo.base import BaseDAO
from app.db.models.test import Question
from app.db.db_config import async_session_maker
from sqlalchemy import select, update, and_, or_
from datetime import timezone
from typing import List, Dict
from app.schema.question import SQuestionUpdate

class QuestionDAO(BaseDAO):

    model = Question

    @classmethod
    async def get_test_questions(cls, test_id: int, user_id: int | None = None, since=None, until=None):
        async with async_session_maker() as session:
            if since is not None and getattr(since, "tzinfo", None) is not None:
                since = since.astimezone(timezone.utc).replace(tzinfo=None)
            if until is not None and getattr(until, "tzinfo", None) is not None:
                until = until.astimezone(timezone.utc).replace(tzinfo=None)

            query = select(cls.model).where(cls.model.test_id == test_id)
            if user_id is not None:
                query = query.where(cls.model.user_id == user_id)
            if since is not None:
                query = query.where(cls.model.created_at > since)
            if until is not None:
                query = query.where(cls.model.created_at <= until)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def get_questions_by_word_ids(cls, word_ids: list):
        """Get all questions by list of word IDs"""
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.word_id.in_(word_ids))
            result = await session.execute(query)
            return result.scalars().all()
        

    @classmethod
    async def update_test_question(cls, test_id: int, question_id: int, data: SQuestionUpdate):
        async with async_session_maker() as session:
            final_data = data.dict(exclude_unset=True)

            query = update(cls.model).where(cls.model.id == question_id, cls.model.test_id == test_id).values(**final_data)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def get_test_questions_bulk(
        cls,
        test_id_since_until_map: Dict[int, Dict[str, timezone]],
        is_placement_test_map: Dict[int, bool],
        user_id: int
    ) -> List[Question]:
        async with async_session_maker() as session:
            conditions = []
            for test_id, times in test_id_since_until_map.items():
                since, until = times.get("since"), times.get("until")
                test_cond = [cls.model.test_id == test_id]
                
                if not is_placement_test_map.get(test_id, False):
                    test_cond.append(cls.model.user_id == user_id)
                else:
                    test_cond.append(cls.model.user_id == None)
                
                if since: test_cond.append(cls.model.created_at > since)
                if until: test_cond.append(cls.model.created_at <= until)
                conditions.append(and_(*test_cond))
            
            if not conditions: return []
            query = select(cls.model).where(or_(*conditions))
            result = await session.execute(query)
            return result.scalars().all()

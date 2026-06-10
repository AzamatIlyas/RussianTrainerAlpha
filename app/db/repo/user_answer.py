
from app.db.models.test import Answer
from app.db.repo.base import BaseDAO
from app.db.models.user_answer import UserAnswer
from app.db.db_config import async_session_maker
from sqlalchemy import select, func, and_, tuple_
from typing import List, Optional, Dict
from datetime import timezone
from datetime import date

class UserAnswerDAO(BaseDAO):
    model = UserAnswer


    @classmethod
    async def get_answer_count(cls, user_id: int, test_id: int):
        async with async_session_maker() as session:
            query = (
                select(func.count(UserAnswer.id))
                .join(Answer, UserAnswer.answer_id == Answer.id)
                .where(UserAnswer.user_id == user_id)
                .where(UserAnswer.test_id == test_id)
                .where(Answer.is_correct == True)
            )
            result = await session.execute(query)
            return result.scalar()
        
    @classmethod
    async def existing_test(cls, user_id: int, test_id: int):
        async with async_session_maker() as session:
            query = (
                select(UserAnswer)
                .where(UserAnswer.user_id == user_id)
                .where(UserAnswer.test_id == test_id)
            )   
            result = await session.execute(query)
            return result.scalars().first()

    @classmethod
    async def count_tests_completed(cls, user_id: int) -> int:
        async with async_session_maker() as session:
            query = (
                select(func.count(func.distinct(tuple_(UserAnswer.test_id, UserAnswer.answered_at))))
                .where(UserAnswer.user_id == user_id)
            )
            result = await session.execute(query)
            return result.scalar() or 0

    @classmethod
    async def get_last_test_time(cls, user_id: int, test_id: int | None = None, exclude_test_id: int | None = None):
        async with async_session_maker() as session:
            query = select(func.max(UserAnswer.answered_at)).where(UserAnswer.user_id == user_id)
            if test_id is not None:
                query = query.where(UserAnswer.test_id == test_id)
            if exclude_test_id is not None:
                query = query.where(UserAnswer.test_id != exclude_test_id)
            result = await session.execute(query)
            return result.scalar()

    @classmethod
    async def get_prev_test_time(cls, user_id: int, test_id: int, before_time):
        async with async_session_maker() as session:
            if before_time is not None and getattr(before_time, "tzinfo", None) is None:
                before_time = before_time.replace(tzinfo=timezone.utc)
            query = (
                select(func.max(UserAnswer.answered_at))
                .where(UserAnswer.user_id == user_id)
                .where(UserAnswer.test_id == test_id)
                .where(UserAnswer.answered_at < before_time)
            )
            result = await session.execute(query)
            return result.scalar()

    @classmethod
    async def get_user_answers_for_questions(
        cls,
        user_id: int,
        test_id: int,
        question_ids: list[int],
        since=None,
        until=None
    ):
        if not question_ids:
            return []
        async with async_session_maker() as session:
            if since is not None and getattr(since, "tzinfo", None) is None:
                since = since.replace(tzinfo=timezone.utc)
            if until is not None and getattr(until, "tzinfo", None) is None:
                until = until.replace(tzinfo=timezone.utc)
            query = (
                select(UserAnswer)
                .where(UserAnswer.user_id == user_id)
                .where(UserAnswer.test_id == test_id)
                .where(UserAnswer.question_id.in_(question_ids))
            )
            if since is not None:
                query = query.where(UserAnswer.answered_at > since)
            if until is not None:
                query = query.where(UserAnswer.answered_at <= until)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def get_answer_dates(cls, user_id: int) -> list[date]:
        async with async_session_maker() as session:
            query = (
                select(func.date(UserAnswer.answered_at))
                .where(UserAnswer.user_id == user_id)
                .distinct()
            )
            result = await session.execute(query)
            return [d for d in result.scalars().all() if d is not None]

    @classmethod
    async def get_last_test_times_bulk(cls, user_id: int, test_ids: List[int]) -> Dict[int, Optional[date]]:
        async with async_session_maker() as session:
            query = select(
                UserAnswer.test_id,
                func.max(UserAnswer.answered_at).label("last_test_at")
            ).where(
                and_(UserAnswer.user_id == user_id, UserAnswer.test_id.in_(test_ids))
            ).group_by(UserAnswer.test_id)
            result = await session.execute(query)
            return {row.test_id: row.last_test_at for row in result.all()}

    @classmethod
    async def get_prev_test_times_bulk(cls, user_id: int, test_id_last_test_at_map: Dict[int, date]) -> Dict[int, Optional[date]]:
        async with async_session_maker() as session:
            results = {}
            for test_id, last_at in test_id_last_test_at_map.items():
                if last_at is not None and getattr(last_at, "tzinfo", None) is None:
                    last_at = last_at.replace(tzinfo=timezone.utc)
                query = select(func.max(UserAnswer.answered_at)).where(
                    and_(
                        UserAnswer.user_id == user_id,
                        UserAnswer.test_id == test_id,
                        UserAnswer.answered_at < last_at
                    )
                )
                result = await session.execute(query)
                results[test_id] = result.scalar()
            return results

    @classmethod
    async def get_user_answers_for_questions_bulk(
        cls,
        user_id: int,
        question_ids: List[int]
    ) -> List[UserAnswer]:
        async with async_session_maker() as session:
            if not question_ids: return []
            query = select(UserAnswer).where(
                and_(UserAnswer.user_id == user_id, UserAnswer.question_id.in_(question_ids)))
            result = await session.execute(query)
            return result.scalars().all()

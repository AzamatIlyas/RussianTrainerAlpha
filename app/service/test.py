import asyncio

from app.schema.test import STestRequest
from app.db.repo.test import TestDAO
from app.db.db_config import async_session_maker
from app.db.repo.word import WordDAO
from app.db.repo.user_answer import UserAnswerDAO
from app.db.repo.user import UserDAO
from app.db.models.word import Word
from app.db.models.test import Test, Question, Answer
from sqlalchemy import select
from collections import defaultdict
from random import shuffle, sample
from fastapi import HTTPException
from datetime import timezone

class TestService:

    @classmethod
    async def _get_test_or_404(cls, test_id: int):
        test = await TestDAO.get_by_id(id=test_id)
        if not test:
            raise HTTPException(status_code=404, detail="Test not found")
        return test

    @classmethod
    async def create_test(cls, test: STestRequest):
        return await TestDAO.create(title=test.title)
    
    @classmethod
    async def get_all_tests(cls):
        return await TestDAO.get_all()

    @classmethod
    async def get_all_tests_for_user(cls, user_id: int):
        tests = await TestDAO.get_all()
        user = await UserDAO.get_by_id(id=user_id)

        placement_completed = False
        if user and user.level_id is not None:
            placement_completed = True
        else:
            placement_completed = bool(
                await UserAnswerDAO.existing_test(user_id=user_id, test_id=1)
            )

        if placement_completed:
            tests = [test for test in tests if test.id != 1]

        return tests
    
    @classmethod
    async def get_test(cls, test_id: int):
        return await cls._get_test_or_404(test_id=test_id)
    
    @classmethod
    async def update_test(cls, test_id: int, data: STestRequest):
        await cls._get_test_or_404(test_id=test_id)
        await TestDAO.update_test(test_id=test_id, data=data)
        return await TestDAO.get_by_id(id=test_id)
    
    @classmethod
    async def get_test_questions(cls, test_id: int, user_id: int = None):
        """
        Generate dynamic test questions and store them in database.
        Returns questions with answers for a specific test.
        """
        async with async_session_maker() as session:
            # 1. Get the test
            test = await session.get(Test, test_id)
            if not test:
                raise HTTPException(status_code=404, detail="Test not found")

            is_placement_test = test.id == 1
            if is_placement_test and user_id is not None:
                existing = await UserAnswerDAO.existing_test(user_id=user_id, test_id=test_id)
                if existing:
                    raise HTTPException(
                        status_code=400,
                        detail="Placement test already completed."
                    )

            # 2. Return existing questions if they already exist
            query = select(Question).where(Question.test_id == test_id)
            if not is_placement_test and user_id is not None:
                last_test_at = await UserAnswerDAO.get_last_test_time(user_id=user_id, test_id=test_id)
                if last_test_at is not None and getattr(last_test_at, "tzinfo", None) is not None:
                    last_test_at = last_test_at.astimezone(timezone.utc).replace(tzinfo=None)
                query = query.where(Question.user_id == user_id)
                if last_test_at is not None:
                    query = query.where(Question.created_at > last_test_at)
            else:
                query = query.where(Question.user_id == None)

            result = await session.execute(query)
            existing_questions = result.scalars().all()

            if existing_questions:
                question_ids = [q.id for q in existing_questions]
                answers_query = select(Answer).where(Answer.question_id.in_(question_ids))
                answers_result = await session.execute(answers_query)
                answers = answers_result.scalars().all()

                answers_by_question = defaultdict(list)
                for a in answers:
                    answers_by_question[a.question_id].append(a)

                questions_data = []
                for q in existing_questions:
                    questions_data.append({
                        "id": q.id,
                        "question_text": q.question_text,
                        "answers": [
                            {
                                "id": a.id,
                                "text": a.answer_text,
                                "is_correct": a.is_correct
                            }
                            for a in answers_by_question.get(q.id, [])
                        ]
                    })
                return questions_data
            
            # 3. For dynamic tests: Get available words
            if not is_placement_test and user_id is not None:
                last_test_at = await UserAnswerDAO.get_last_test_time(user_id=user_id, test_id=test_id)
                learned_count = await WordDAO.count_learned_since(user_id=user_id, since=last_test_at)
                if learned_count < 20:
                    raise HTTPException(
                        status_code=400,
                        detail="You need to learn 20 words since the last test to start this test."
                    )

                selected_words = await WordDAO.get_learned_words_since(
                    user_id=user_id,
                    since=last_test_at,
                    limit=20
                )
                available_words = selected_words
            else:
                query = select(Word)
                if test.level_id:
                    query = query.where(Word.level_id == test.level_id)

                result = await session.execute(query)
                available_words = result.scalars().all()

                if not available_words:
                    return []

                # Select random words
                selected_words = sample(available_words, min(test.question_count, len(available_words)))
            
            # 5. Generate and store questions in database
            questions_data = []
            
            for idx, word in enumerate(selected_words):
                # Alternate between Russian->Kazakh and Kazakh->Russian
                question_type = "russian_to_kazakh" if idx % 2 == 0 else "kazakh_to_russian"
                
                if question_type == "russian_to_kazakh":
                    question_text = f"Переведи на казахский: {word.russian}"
                    correct_answer = word.kazakh
                    wrong_words = sample(
                        [w for w in available_words if w.id != word.id],
                        min(3, len(available_words) - 1)
                    )
                    wrong_answers = [w.kazakh for w in wrong_words]
                else:
                    question_text = f"Переведи на русский: {word.kazakh}"
                    correct_answer = word.russian
                    wrong_words = sample(
                        [w for w in available_words if w.id != word.id],
                        min(3, len(available_words) - 1)
                    )
                    wrong_answers = [w.russian for w in wrong_words]
                
                # Create and store question
                new_question = Question(
                    test_id=test_id,
                    word_id=word.id,
                    user_id=None if is_placement_test else user_id,
                    question_text=question_text
                )
                session.add(new_question)
                await session.flush()  # Get the question ID
                
                # Create answer options - shuffle them
                all_answers = [correct_answer] + wrong_answers
                shuffle(all_answers)
                
                answers_list = []
                for answer_text in all_answers:
                    new_answer = Answer(
                        question_id=new_question.id,
                        answer_text=answer_text,
                        is_correct=(answer_text == correct_answer)
                    )
                    session.add(new_answer)
                    answers_list.append(new_answer)
                
                await session.flush()  # Get answer IDs
                
                questions_data.append({
                    "id": new_question.id,
                    "question_text": question_text,
                    "answers": [
                        {
                            "id": a.id,
                            "text": a.answer_text,
                            "is_correct": a.is_correct
                        }
                        for a in answers_list
                    ]
                })
            
            await session.commit()
            return questions_data

    @classmethod
    async def get_test_progress(cls, test_id: int, user_id: int):
        await cls._get_test_or_404(test_id=test_id)
        if test_id == 1:
            existing = await UserAnswerDAO.existing_test(user_id=user_id, test_id=test_id)
            return {
                "learned_since_last_test": 0,
                "required": 0,
                "ready": existing is None
            }

        last_test_at = await UserAnswerDAO.get_last_test_time(user_id=user_id, test_id=test_id)
        learned_since = await WordDAO.count_learned_since(user_id=user_id, since=last_test_at)
        required = 20
        return {
            "learned_since_last_test": learned_since,
            "required": required,
            "ready": learned_since >= required
        }

    @classmethod
    async def get_multi_test_progress(cls, test_ids: list[int], user_id: int):
        tasks = [cls.get_test_progress(tid, user_id) for tid in test_ids]
        return await asyncio.gather(*tasks)

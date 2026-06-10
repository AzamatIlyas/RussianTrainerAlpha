import asyncio
from collections import defaultdict
from datetime import timezone

from app.schema.answer import SAnswerSubmit
from app.db.repo.user_answer import UserAnswerDAO
from app.db.repo.question import QuestionDAO
from app.db.repo.user import UserDAO
from app.db.repo.test import TestDAO
from app.db.repo.level import LevelDAO
from app.db.repo.answer import AnswerDAO
from fastapi import HTTPException
from app.service.word import WordService

class AnswerService:
    PLACEMENT_LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

    @classmethod
    async def _resolve_placement_level_id(cls, correct_answers: int, total_questions: int) -> int:
        levels = await LevelDAO.get_all()
        if not levels:
            raise HTTPException(status_code=500, detail="Levels are not configured")

        if total_questions <= 0:
            return levels[0].id

        score_percent = (correct_answers / total_questions) * 100.0

        if score_percent < 20:
            bucket_index = 0
        elif score_percent < 40:
            bucket_index = 1
        elif score_percent < 60:
            bucket_index = 2
        elif score_percent < 80:
            bucket_index = 3
        elif score_percent < 90:
            bucket_index = 4
        else:
            bucket_index = 5

        by_name = {str(level.name).upper(): level for level in levels if level.name}
        target_name = cls.PLACEMENT_LEVELS[min(bucket_index, len(cls.PLACEMENT_LEVELS) - 1)]
        matched = by_name.get(target_name)
        if matched:
            return matched.id

        ordered = sorted(levels, key=lambda item: item.id)
        return ordered[min(bucket_index, len(ordered) - 1)].id

    @classmethod
    async def get_question_answer(cls, test_id: int, question_id: int):
        question = await QuestionDAO.get_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        if question.test_id != test_id:
            raise HTTPException(status_code=404, detail="Question not found for this test")

        answers = await AnswerDAO.get_question_answers(question_id=question_id)
        return [
            {
                "id": a.id,
                "text": a.answer_text,
                "is_correct": a.is_correct,
            }
            for a in answers
        ]
    
    @classmethod
    async def submit_answer(cls, test_id: int, answers: list[SAnswerSubmit], user_id: int):
        test = await TestDAO.get_by_id(id=test_id)
        if not test:
            raise HTTPException(status_code=404, detail="Test not found")
        is_placement_test = test_id == 1
        if is_placement_test:
            existing = await UserAnswerDAO.existing_test(user_id=user_id, test_id=test_id)
            if existing:
                raise HTTPException(status_code=400, detail="You have already completed this test.")

        question_ids = set()
        for ans in answers:
            if isinstance(ans, dict):
                question_ids.add(ans.get("question_id"))
            else:
                question_ids.add(ans.question_id)
        question_ids.discard(None)

        if not question_ids:
            raise HTTPException(status_code=400, detail="No answers provided")

        last_test_at = None
        if not is_placement_test:
            last_test_at = await UserAnswerDAO.get_last_test_time(user_id=user_id, test_id=test_id)

        questions = await QuestionDAO.get_test_questions(
            test_id=test_id,
            user_id=None if is_placement_test else user_id,
            since=last_test_at
        )
        if not questions:
            raise HTTPException(status_code=400, detail="No active questions for this test")
        valid_question_ids = {q.id for q in questions}
        invalid_question_ids = question_ids - valid_question_ids
        if invalid_question_ids:
            raise HTTPException(
                status_code=400,
                detail="Some questions are no longer available. Please reload the test."
            )

        values = []
        for ans in answers:
            if isinstance(ans, dict):
                question_id = ans.get("question_id")
                answer_id = ans.get("answer_id")
            else:
                question_id = ans.question_id
                answer_id = ans.answer_id

            values.append(
                {
                    "user_id": user_id,
                    "test_id": test_id,
                    "question_id": question_id,
                    "answer_id": answer_id,
                }
            )

        await UserAnswerDAO.bulk_create(values=values)

        correct_answers = await UserAnswerDAO.get_answer_count(user_id=user_id, test_id=test_id)
        total_questions = len(valid_question_ids)

        if is_placement_test:
            level_id = await cls._resolve_placement_level_id(
                correct_answers=correct_answers,
                total_questions=total_questions,
            )

            await cls.add_user_words_by_level(level_id=level_id, user_id=user_id)
            await UserDAO.update(id=user_id, level_id=level_id)

            return {"correct": correct_answers, "level": level_id}

        return {"correct": correct_answers}

    @classmethod
    async def get_test_history(cls, test_id: int, user_id: int):
        test = await TestDAO.get_by_id(id=test_id)
        if not test:
            raise HTTPException(status_code=404, detail="Test not found")

        if test_id == 1:
            placement_done = await UserAnswerDAO.existing_test(user_id=user_id, test_id=1)
            if placement_done:
                return {"test_id": test_id, "submitted_at": None, "questions": []}

        last_test_at = await UserAnswerDAO.get_last_test_time(user_id=user_id, test_id=test_id)
        if last_test_at is None:
            return {"test_id": test_id, "submitted_at": None, "questions": []}

        prev_test_at = await UserAnswerDAO.get_prev_test_time(user_id=user_id, test_id=test_id, before_time=last_test_at)

        is_placement_test = test_id == 1
        questions = await QuestionDAO.get_test_questions(
            test_id=test_id,
            user_id=None if is_placement_test else user_id,
            since=prev_test_at,
            until=last_test_at
        )

        question_ids = [q.id for q in questions]
        user_answers = await UserAnswerDAO.get_user_answers_for_questions(
            user_id=user_id,
            test_id=test_id,
            question_ids=question_ids,
            since=prev_test_at,
            until=last_test_at
        )
        user_answer_map = {ua.question_id: ua.answer_id for ua in user_answers}

        answers = await AnswerDAO.get_answers_by_question_ids(question_ids=question_ids)
        answers_by_question = {}
        for a in answers:
            answers_by_question.setdefault(a.question_id, []).append(a)

        questions_data = []
        for q in questions:
            answers_data = [
                {
                    "id": a.id,
                    "text": a.answer_text,
                    "is_correct": a.is_correct
                }
                for a in answers_by_question.get(q.id, [])
            ]
            questions_data.append(
                {
                    "id": q.id,
                    "question_text": q.question_text,
                    "answers": answers_data,
                    "user_answer_id": user_answer_map.get(q.id)
                }
            )

        return {"test_id": test_id, "submitted_at": last_test_at, "questions": questions_data}

    @classmethod
    async def get_tests_history_bulk(cls, test_ids: list[int], user_id: int):
        if not test_ids:
            return {"items": []}

        placement_done = await UserAnswerDAO.existing_test(user_id=user_id, test_id=1)
        if placement_done:
            test_ids = [tid for tid in test_ids if tid != 1]

        if not test_ids:
            return {"items": []}

        for test_id in test_ids:
            pass # Initial validation moved to bulk fetch

        tests = await TestDAO.get_by_ids(test_ids)
        if len(tests) != len(test_ids):
            found_test_ids = {t.id for t in tests}
            missing_ids = set(test_ids) - found_test_ids
            raise HTTPException(status_code=404, detail=f"Tests {list(missing_ids)} not found")

        test_map = {t.id: t for t in tests}
        is_placement_test_map = {t.id: (t.id == 1) for t in tests}

        # 1. Get last_test_at for all tests in bulk
        last_test_times = await UserAnswerDAO.get_last_test_times_bulk(user_id=user_id, test_ids=test_ids)

        # 2. Get prev_test_at for all tests in bulk
        tests_with_last_time = {tid: lt for tid, lt in last_test_times.items() if lt is not None}
        prev_test_times = await UserAnswerDAO.get_prev_test_times_bulk(user_id=user_id, test_id_last_test_at_map=tests_with_last_time)

        # Prepare time ranges for question fetching
        test_id_since_until_map = {}
        for test_id in test_ids:
            last_test_at = last_test_times.get(test_id)
            prev_test_at = prev_test_times.get(test_id)

            if last_test_at is None:
                test_id_since_until_map[test_id] = {"since": None, "until": None}
            else:
                # Adjust timezone if necessary, as in get_test_questions
                if getattr(last_test_at, "tzinfo", None) is not None:
                    last_test_at = last_test_at.astimezone(timezone.utc).replace(tzinfo=None)
                if prev_test_at is not None and getattr(prev_test_at, "tzinfo", None) is not None:
                    prev_test_at = prev_test_at.astimezone(timezone.utc).replace(tzinfo=None)

                test_id_since_until_map[test_id] = {
                    "since": prev_test_at,
                    "until": last_test_at
                }

        # 3. Get all relevant questions in bulk
        all_questions = await QuestionDAO.get_test_questions_bulk(
            test_id_since_until_map=test_id_since_until_map,
            is_placement_test_map=is_placement_test_map,
            user_id=user_id
        )
        questions_by_test_id = defaultdict(list)
        question_ids_in_history = []
        for q in all_questions:
            questions_by_test_id[q.test_id].append(q)
            question_ids_in_history.append(q.id)

        # 4. Get all user answers in bulk
        all_user_answers = await UserAnswerDAO.get_user_answers_for_questions_bulk(
            user_id=user_id,
            question_ids=question_ids_in_history
        )
        user_answer_map = {} # (question_id, test_id) -> user_answer
        for ua in all_user_answers:
            user_answer_map[(ua.question_id, ua.test_id)] = ua.answer_id

        # 5. Get all answer options in bulk
        all_answers = await AnswerDAO.get_answers_by_question_ids_bulk(question_ids=question_ids_in_history)
        answers_by_question = defaultdict(list)
        for a in all_answers:
            answers_by_question[a.question_id].append(a)

        items = []
        for test_id in test_ids:
            last_test_at = last_test_times.get(test_id)
            questions_data = []
            for q in questions_by_test_id[test_id]:
                answers_data = [
                    {"id": a.id, "text": a.answer_text, "is_correct": a.is_correct}
                    for a in answers_by_question.get(q.id, [])
                ]
                questions_data.append({
                    "id": q.id,
                    "question_text": q.question_text,
                    "answers": answers_data,
                    "user_answer_id": user_answer_map.get((q.id, test_id))
                })
            items.append({"test_id": test_id, "submitted_at": last_test_at, "questions": questions_data})

        return {"items": items}

    @classmethod
    async def add_user_words_by_level(cls, level_id: int, user_id: int):
        words = await WordService.get_words_by_level(level_id=level_id)
        values = [
            {"word_id": word.id, "user_id": user_id, "learned": False, "correct_answers": 0}
            for word in words
        ]
        await WordService.add_user_word_by_level(values=values)

        

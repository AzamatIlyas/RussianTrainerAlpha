from fastapi import APIRouter, Depends
from app.service.test import TestService
from app.schema.test import (
    STestRequest,
    STestResponse,
    STestQuestion,
    STestProgressResponse,
    STestHistoryResponse,
    STestHistoryBulkRequest,
    STestHistoryBulkResponse,
    STestSubmitResponse,
    SAnswerOption,
)
from app.service.question import QuestionService
from app.schema.question import SQuestionRequest, SQuestionUpdate
from app.service.answer import AnswerService
from app.schema.user import SUserResponse
from app.api.dependencies import get_current_user
from app.schema.answer import SQuestionAnswer

router = APIRouter(
    prefix="/tests",
    tags=["tests"]
)


@router.post("/", response_model=STestResponse)
async def create_test(test: STestRequest):
    return await TestService.create_test(test=test)

@router.get("/", response_model=list[STestResponse])
async def get_all_test(user: SUserResponse = Depends(get_current_user)):
    return await TestService.get_all_tests_for_user(user_id=user.id)

@router.get("/{test_id}", response_model=STestResponse)
async def get_test(test_id: int):
    return await TestService.get_test(test_id=test_id)

@router.patch("/{test_id}", response_model=STestResponse)
async def update_test(test_id: int, data: STestRequest):
    return await TestService.update_test(test_id=test_id, data=data)

@router.get("/{test_id}/questions", response_model=list[STestQuestion])
async def get_test_questions(test_id: int, user: SUserResponse = Depends(get_current_user)):
    # Use new dynamic question generation
    return await TestService.get_test_questions(test_id=test_id, user_id=user.id)

@router.get("/{test_id}/progress", response_model=STestProgressResponse)
async def get_test_progress(test_id: int, user: SUserResponse = Depends(get_current_user)):
    return await TestService.get_test_progress(test_id=test_id, user_id=user.id)

@router.get("/progress/all")
async def get_all_tests_progress(user: SUserResponse = Depends(get_current_user)):
    tests = await TestService.get_all_tests_for_user(user_id=user.id)
    test_ids = [t.id for t in tests]
    progress_data = await TestService.get_multi_test_progress(test_ids=test_ids, user_id=user.id)
    return {tid: prog for tid, prog in zip(test_ids, progress_data)}

@router.get("/{test_id}/history", response_model=STestHistoryResponse)
async def get_test_history(test_id: int, user: SUserResponse = Depends(get_current_user)):
    return await AnswerService.get_test_history(test_id=test_id, user_id=user.id)

@router.post("/history/bulk", response_model=STestHistoryBulkResponse)
async def get_tests_history_bulk(payload: STestHistoryBulkRequest, user: SUserResponse = Depends(get_current_user)):
    return await AnswerService.get_tests_history_bulk(test_ids=payload.test_ids, user_id=user.id)


@router.post("/{test_id}/questions")
async def create_test_question(test_id: int, question: SQuestionRequest):
    return await QuestionService.create_test_question(test_id=test_id, question=question)

@router.patch("/{test_id}/questions/{question_id}")
async def update_test_question(test_id: int, question_id: int, data: SQuestionUpdate):
    return await QuestionService.update_test_question(test_id=test_id, question_id=question_id, data=data)

@router.get("/{test_id}/questions/{question_id}/answers", response_model=list[SAnswerOption])
async def get_question_answers(test_id: int, question_id: int):
    return await AnswerService.get_question_answer(test_id=test_id, question_id=question_id)

@router.post("/{test_id}/submit", response_model=STestSubmitResponse)
async def submit_test(test_id: int, answers: SQuestionAnswer, user: SUserResponse = Depends(get_current_user)):
    return await AnswerService.submit_answer(test_id=test_id, answers=[a.dict() for a in answers.answers], user_id=user.id)

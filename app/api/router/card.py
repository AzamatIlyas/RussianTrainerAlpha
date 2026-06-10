from fastapi import APIRouter, Depends
from app.service.word import WordService
from app.schema.user import SUserResponse
from app.api.dependencies import get_current_user

router = APIRouter(
    prefix="/cards",
    tags=["cards"]
)


@router.get("/")
async def get_cards(user: SUserResponse = Depends(get_current_user)):
    return await WordService.get_words_for_practice(user_id=user.id)

@router.post("/{word_id}/correct")
async def answer_to_card(word_id: int, user: SUserResponse = Depends(get_current_user)):
    return await WordService.answer_to_card(word_id=word_id, user_id=user.id, is_correct=True)

@router.post("/{word_id}/wrong")
async def answer_to_card(word_id: int, user: SUserResponse = Depends(get_current_user)):
    return await WordService.answer_to_card(word_id=word_id, user_id=user.id, is_correct=False)
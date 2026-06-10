from typing import Optional

from fastapi import APIRouter, Depends

from app.schema.user import SUserResponse,SUserUpdate
from app.schema.stats import SUserStats
from app.service.user import UserService
from app.service.word import WordService
from app.api.dependencies import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

@router.get("/", response_model=list[SUserResponse])
async def get_all_users():
    return await UserService.get_all_users()


@router.get("/me", response_model=SUserResponse)
async def get_user_profile(user: SUserResponse = Depends(get_current_user)):
    return user

@router.patch("/me")
async def update_user(data: SUserUpdate, user: SUserResponse = Depends(get_current_user)):
    return await UserService.update_user(data=data, user_id=user.id)


@router.get("/me/words")
async def get_my_word(learned: Optional[bool] = None,user: SUserResponse = Depends(get_current_user)):
    return await WordService.get_user_words(user_id=user.id, learned=learned)

@router.post("/me/words/{word_id}")
async def add_word(word_id: int, user: SUserResponse = Depends(get_current_user)):
    return await WordService.add_user_word(word_id=word_id, user_id=user.id)

@router.get("/me/level")
async def get_user_level(user: SUserResponse = Depends(get_current_user)):
    # return await UserService.get_user_level(user_id=user.id)
    return user.level

@router.get("/me/stats", response_model=SUserStats)
async def get_user_stats(user: SUserResponse = Depends(get_current_user)):
    return await UserService.get_user_stats(user=user)

# @router.get("/me/words/practice")
# async def get_words_for_practice():
#     return await WordService

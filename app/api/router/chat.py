
from fastapi import APIRouter, Depends
from app.service.chat import ChatService
from app.schema.chat import SChatRequest
from app.api.dependencies import get_current_user
from app.schema.user import SUserResponse

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/")
async def send_message(
    data: SChatRequest,
    user: SUserResponse = Depends(get_current_user)
):
    return await ChatService.chat(user_id=user.id, message=data.message)

@router.get("/history")
async def get_history(user: SUserResponse = Depends(get_current_user)):
    return await ChatService.get_history(user_id=user.id)

@router.delete("/history")
async def clear_history(user: SUserResponse = Depends(get_current_user)):
    return await ChatService.clear_history(user_id=user.id)
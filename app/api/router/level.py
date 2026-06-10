from fastapi import APIRouter
from app.service.level import LevelService

router = APIRouter(
    prefix="/levels",
    tags=["levels"]
)


@router.get("/")
async def get_levels():
    return await LevelService.get_levels()
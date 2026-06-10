from fastapi import APIRouter

router = APIRouter(
    prefix="/practice",
    tags=["practice"]
)

# @router.post("/")
# async def 
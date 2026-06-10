from fastapi import APIRouter
from app.service.word import WordService
from app.schema.word import SWordRequest

router = APIRouter(
    prefix="/words",
    tags=["words"]
)


@router.get("/")
async def get_all_words():
    return await WordService.get_all_words()


@router.get("/{word_id}")
async def get_word(word_id: int):
    return await WordService.get_word(word_id=word_id)


@router.post("/")
async def create_word(word: SWordRequest):
    return await WordService.add_word(word=word)
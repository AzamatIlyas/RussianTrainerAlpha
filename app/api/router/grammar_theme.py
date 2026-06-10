
from fastapi import APIRouter, HTTPException
from app.service.grammar_theme import GrammarThemeService
from app.schema.grammar_theme import SGrammarTheme, SGrammarQuestion, SGrammarThemeDetail

router = APIRouter(
    prefix="/grammar",
    tags=["grammar"]
)


@router.get("/themes", response_model=list[SGrammarTheme])
async def get_all_themes():
    """Get all grammar themes"""
    themes = await GrammarThemeService.get_all_themes()
    return themes


@router.get("/themes/{theme_id}", response_model=SGrammarThemeDetail)
async def get_theme(theme_id: int):
    """Get a specific grammar theme with its questions"""
    theme = await GrammarThemeService.get_theme(theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return theme


@router.get("/themes/{theme_id}/questions", response_model=list[SGrammarQuestion])
async def get_theme_questions(theme_id: int):
    """Get all questions for a specific grammar theme"""
    questions = await GrammarThemeService.get_theme_questions(theme_id)
    return questions



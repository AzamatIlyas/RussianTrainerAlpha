import asyncio
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.db.db_config import async_session_maker
import time

from app.api.router.user import router as user_router
from app.api.router.level import router as level_router
from app.api.router.word import router as word_router
from app.api.router.test import router as test_router
from app.api.router.auth import router as auth_router
from app.api.router.card import router as card_router
from app.api.router.book import router as book_router
from app.api.router.chat import router as chat_router
from app.api.router.grammar_theme import router as grammar_router

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(name)s | %(message)s"
)


logger = logging.getLogger("timing")



async def keep_neon_alive():
    while True:
        await asyncio.sleep(240)  # каждые 4 минуты
        try:
            async with async_session_maker() as session:
                await session.execute(text("SELECT 1"))
        except Exception:
            pass

@asynccontextmanager
async def lifespan(app: FastAPI):
    # прогрев при старте
    async with async_session_maker() as session:
        await session.execute(text("SELECT 1"))
    
    task = asyncio.create_task(keep_neon_alive())
    yield
    task.cancel()



app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def log_request_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = (time.perf_counter() - start) * 1000  # в миллисекундах
    
    logger.info(f"{request.method} {request.url.path} → {response.status_code} | {duration:.0f}ms")
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173","http://localhost:2006", "https://russian-trainer.vercel.app" ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(level_router)
app.include_router(word_router)
app.include_router(test_router)
app.include_router(card_router)
app.include_router(book_router)
app.include_router(chat_router)
app.include_router(grammar_router)
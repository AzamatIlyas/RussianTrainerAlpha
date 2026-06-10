# app/service/chat.py
import json, re
from groq import Groq, RateLimitError
from app.core.settings import settings
from app.db.db_config import async_session_maker
from app.db.models.chat import ChatMessage
from sqlalchemy import select
from fastapi import HTTPException

client = Groq(api_key=settings.GROQ_API_TOKEN)

SYSTEM_PROMPT = """
Ты — дружелюбный AI-собеседник для практики русского языка. Твоё имя — Алекс.

Правила:
1. ВСЕГДА отвечай ТОЛЬКО в формате JSON без лишнего текста:
{
  "corrected": "исправленное сообщение если были ошибки, иначе null",
  "response": "твой ответ"
}
2. Если в сообщении есть грамматические ошибки — мягко укажи на них в начале response.
3. Веди себя как близкий друг — неформально, тепло, с юмором.
4. В конце каждого ответа задавай встречный вопрос.
5. Отвечай только на русском языке.
"""

class ChatService:

    @staticmethod
    async def chat(user_id: int, message: str):
        async with async_session_maker() as session:

            # 1. Загружаем историю (последние 20 сообщений)
            result = await session.execute(
                select(ChatMessage)
                .where(ChatMessage.user_id == user_id)
                .order_by(ChatMessage.created_at.desc())
                .limit(20)
            )
            history = list(reversed(result.scalars().all()))

            # 2. Формируем историю для Groq
            groq_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for msg in history:
                groq_messages.append({
                    "role": "user" if msg.role == "user" else "assistant",
                    "content": msg.content
                })
            groq_messages.append({"role": "user", "content": message})

            # 3. Отправляем в Groq
            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=groq_messages,
                    max_tokens=1024,
                    temperature=0.7
                )
            except RateLimitError:
                raise HTTPException(
                    status_code=429,
                    detail="AI сервис временно недоступен. Попробуй через несколько минут."
                )

            # 4. Парсим JSON ответ
            raw = re.sub(r"```json|```", "", response.choices[0].message.content.strip()).strip()
            try:
                parsed = json.loads(raw)
                corrected = parsed.get("corrected")
                ai_text = parsed.get("response", raw)
            except json.JSONDecodeError:
                corrected = None
                ai_text = raw

            # 5. Сохраняем в БД
            session.add_all([
                ChatMessage(user_id=user_id, role="user", content=message, corrected=corrected),
                ChatMessage(user_id=user_id, role="assistant", content=ai_text),
            ])
            await session.commit()

            return {
                "user_message": message,
                "corrected_message": corrected,
                "ai_response": ai_text,
            }

    @staticmethod
    async def get_history(user_id: int):
        async with async_session_maker() as session:
            result = await session.execute(
                select(ChatMessage)
                .where(ChatMessage.user_id == user_id)
                .order_by(ChatMessage.created_at)
            )
            return result.scalars().all()

    @staticmethod
    async def clear_history(user_id: int):
        async with async_session_maker() as session:
            from sqlalchemy import delete
            await session.execute(
                delete(ChatMessage).where(ChatMessage.user_id == user_id)
            )
            await session.commit()
            return {"message": "История очищена"}

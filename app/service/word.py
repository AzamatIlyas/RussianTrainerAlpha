
from app.db.repo.word import WordDAO
from app.db.repo.question import QuestionDAO
from app.db.repo.test import TestDAO
import random
from app.db.repo.user_word import UserWordDAO
from fastapi import HTTPException
from app.service.user import UserService
from app.schema.user import SUserUpdate
from app.schema.word import SWordRequest
from datetime import datetime
from app.db.repo.user_answer import UserAnswerDAO

class WordService:

    @classmethod
    async def get_all_words(cls):
        return await WordDAO.get_all()
    
    @classmethod
    async def add_word(cls, word: SWordRequest):
        return await WordDAO.create(russian=word.russian, kazakh=word.kazakh, level_id=word.level_id)

    @classmethod
    async def get_word(cls, word_id: int):
        return await WordDAO.get_by_id(id=word_id)
    
    @classmethod
    async def get_user_words(cls, user_id: int, learned: bool):
        return await WordDAO.get_user_words(user_id=user_id, learned=learned)
    
    @classmethod
    async def add_user_word(cls, word_id: int, user_id: int):
        return await WordDAO.add_user_word(word_id=word_id, user_id=user_id)
    
    @classmethod
    async def get_words_for_practice(cls, user_id: int):
        last_test_at = await UserAnswerDAO.get_last_test_time(user_id=user_id, exclude_test_id=1)
        learned_since = await WordDAO.count_learned_since(user_id=user_id, since=last_test_at)
        if learned_since >= 20:
            raise HTTPException(
                status_code=400,
                detail="You have learned 20 words. Please complete the test to continue."
            )
        return await WordDAO.get_words_for_practice(user_id=user_id)
    
    @classmethod
    async def answer_to_card(cls, word_id: int, user_id: int, is_correct: bool): 
        user_word = await WordDAO.get_user_word(word_id=word_id, user_id=user_id)
        if user_word is None:
            raise HTTPException(status_code=404, detail="Сөз табылмады")
        
        xp_gained = 0
        test_created = False
        
        if is_correct:
            if user_word.correct_answers < 3:
                user_word.correct_answers += 1

                if user_word.correct_answers == 3:
                    user_word.learned = True
                    await UserService.update_xp(user_id=user_id, xp=10)
                
        await UserWordDAO.update_user_word(user_id=user_word.user_id, word_id=word_id, correct_answers=user_word.correct_answers, learned=user_word.learned)
        
        return {
            "correct_answers": user_word.correct_answers,
            "learned": user_word.learned,
            "xp_gained": xp_gained,
            "test_created": test_created
        }
    
    @classmethod
    async def get_words_by_level(cls, level_id: int):
        return await WordDAO.get_words_by_level(level_id=level_id)
    
    @classmethod
    async def add_user_word_by_level(cls, values: list):
        return await WordDAO.add_user_word_by_level(values=values)
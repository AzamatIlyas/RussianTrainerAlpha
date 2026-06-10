
from app.db.repo.user import UserDAO
from app.schema.user import SUserResponse, SUserUpdate
from app.db.models.user import User
from app.db.repo.level import LevelDAO
from app.db.repo.word import WordDAO
from app.db.repo.user_answer import UserAnswerDAO
from datetime import date, timedelta
import asyncio

class UserService:
    LEVEL_THRESHOLDS = [
        ("A1", 0),
        ("A2", 1000),
        ("B1", 2500),
        ("B2", 5000),
        ("C1", 10000),
        ("C2", 20000),
    ]

    @classmethod
    async def get_all_users(cls):
        return await UserDAO.get_all()

    @classmethod
    async def get_user_by_email(cls, email: str) -> User:
        return await UserDAO.get_user_by_email(email)
    
    @classmethod
    async def create_user(cls, first_name: str, last_name: str, email: str, password: str):
        return await UserDAO.create(
            first_name=first_name, 
            last_name=last_name,
            email=email, 
            password=password
            )

    @classmethod
    async def get_user_by_id(cls, id: int) -> SUserResponse:
        return await UserDAO.get_by_id(id=id)
    
    @classmethod
    async def update_user(cls, user_id: int, data: SUserUpdate):
        return await UserDAO.update_user(id=user_id, data=data)
    
    @classmethod
    async def get_user_profile(cls, user_id: int) -> SUserResponse:
        return await UserDAO.get_user_profile(user_id=user_id)
    

    @classmethod
    async def update_xp(cls, user_id: int, xp: int):
        user = await cls.get_user_by_id(id=user_id)
        current_xp = user.xp or 0
        new_xp = current_xp + xp
        await UserDAO.update_xp(user_id=user_id, xp=new_xp)

        new_level_id = await cls._resolve_level_for_xp(new_xp, current_level_id=user.level_id)
        if new_level_id and new_level_id != user.level_id:
            await UserDAO.update_user(id=user_id, data=SUserUpdate(level_id=new_level_id))
            await cls._grant_level_words(user_id=user_id, level_id=new_level_id)

        return {"xp": new_xp, "level_id": new_level_id or user.level_id}

    @classmethod
    async def _grant_level_words(cls, user_id: int, level_id: int):
        words = await WordDAO.get_words_by_level(level_id=level_id)
        values = [
            {"word_id": word.id, "user_id": user_id, "learned": False, "correct_answers": 0}
            for word in words
        ]
        await WordDAO.add_user_word_by_level(values=values)

    @classmethod
    async def _resolve_level_for_xp(cls, xp: int, current_level_id: int | None):
        levels = await LevelDAO.get_all()
        if not levels:
            return None

        levels_by_name = {level.name: level for level in levels if level.name}
        ordered_levels = sorted(levels, key=lambda lvl: lvl.id)

        candidate_name = None
        for name, threshold in cls.LEVEL_THRESHOLDS:
            if xp >= threshold:
                candidate_name = name

        candidate_level = levels_by_name.get(candidate_name) if candidate_name else None
        if candidate_level:
            candidate_rank = [name for name, _ in cls.LEVEL_THRESHOLDS].index(candidate_name)
            current_rank = cls._get_level_rank(current_level_id, levels_by_name, ordered_levels)
            if current_rank is None or candidate_rank > current_rank:
                return candidate_level.id
            return current_level_id

        # Fallback: match by index if names are not aligned
        threshold_count = len(cls.LEVEL_THRESHOLDS)
        ordered_levels = ordered_levels[:threshold_count]
        candidate_index = 0
        for idx, (_, threshold) in enumerate(cls.LEVEL_THRESHOLDS):
            if xp >= threshold:
                candidate_index = idx
        if ordered_levels:
            candidate_level = ordered_levels[min(candidate_index, len(ordered_levels) - 1)]
            if current_level_id is None:
                return candidate_level.id
            current_rank = cls._get_level_rank(current_level_id, levels_by_name, ordered_levels)
            if current_rank is None or candidate_index > current_rank:
                return candidate_level.id
        return current_level_id

    @staticmethod
    def _get_level_rank(current_level_id: int | None, levels_by_name, ordered_levels):
        if current_level_id is None:
            return None
        for name, _ in UserService.LEVEL_THRESHOLDS:
            level = levels_by_name.get(name)
            if level and level.id == current_level_id:
                return [n for n, _ in UserService.LEVEL_THRESHOLDS].index(name)
        for idx, lvl in enumerate(ordered_levels):
            if lvl.id == current_level_id:
                return idx
        return None

    @staticmethod
    def _calculate_streak(dates: list[date]) -> int:
        if not dates:
            return 0

        date_set = set(dates)
        today = date.today()
        last_activity = max(date_set)

        # Reset streak if the user skipped more than one day.
        if last_activity < (today - timedelta(days=1)):
            return 0

        current = last_activity
        streak = 1
        while (current - timedelta(days=1)) in date_set:
            current = current - timedelta(days=1)
            streak += 1
        return streak

    @classmethod
    async def get_user_stats(cls, user: User):
        # все запросы к БД параллельно
        words_learned, tests_completed, answer_dates = await asyncio.gather(
            WordDAO.count_user_words(user_id=user.id, learned=True),
            UserAnswerDAO.count_tests_completed(user_id=user.id),
            UserAnswerDAO.get_answer_dates(user_id=user.id),
        )

        streak_days = cls._calculate_streak(answer_dates)

        level_name = None
        if user.level_id:
            level = await LevelDAO.get_by_id(id=user.level_id)
            if level:
                level_name = level.name

        achievements = cls._build_achievements(
            xp=user.xp or 0,
            words_learned=words_learned,
            tests_completed=tests_completed,
            streak_days=streak_days,
        )

        return {
            "level": level_name,
            "xp": user.xp or 0,
            "words_learned": words_learned,
            "tests_completed": tests_completed,
            "streak_days": streak_days,
            "achievements": achievements,
        }

    @staticmethod
    def _build_achievements(xp: int, words_learned: int, tests_completed: int, streak_days: int):
        achievements = [
            {
                "code": "first_word",
                "title": "Первые шаги",
                "description": "Изучено 1 слово",
                "current": words_learned,
                "target": 1,
            },
            {
                "code": "twenty_words",
                "title": "Словарный старт",
                "description": "Изучено 20 слов",
                "current": words_learned,
                "target": 20,
            },
            {
                "code": "hundred_words",
                "title": "Словарный запас",
                "description": "Изучено 100 слов",
                "current": words_learned,
                "target": 100,
            },
            {
                "code": "first_test",
                "title": "Первый тест",
                "description": "Пройден 1 тест",
                "current": tests_completed,
                "target": 1,
            },
            {
                "code": "five_tests",
                "title": "Тестовый лидер",
                "description": "Пройдено 5 тестов",
                "current": tests_completed,
                "target": 5,
            },
            {
                "code": "streak_3",
                "title": "Стартовая серия",
                "description": "3 дня подряд",
                "current": streak_days,
                "target": 3,
            },
            {
                "code": "streak_7",
                "title": "Огонь недели",
                "description": "7 дней подряд",
                "current": streak_days,
                "target": 7,
            },
            {
                "code": "streak_30",
                "title": "Марафон",
                "description": "30 дней подряд",
                "current": streak_days,
                "target": 30,
            },
            {
                "code": "xp_1000",
                "title": "Опыт растет",
                "description": "Набрано 1000 XP",
                "current": xp,
                "target": 1000,
            },
            {
                "code": "xp_5000",
                "title": "Опытный ученик",
                "description": "Набрано 5000 XP",
                "current": xp,
                "target": 5000,
            },
        ]

        for achievement in achievements:
            achievement["achieved"] = achievement["current"] >= achievement["target"]
        return achievements
  

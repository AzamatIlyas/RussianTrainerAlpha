from pydantic import BaseModel
from typing import Optional, List


class SAchievement(BaseModel):
    code: str
    title: str
    description: str
    achieved: bool
    current: Optional[int] = None
    target: Optional[int] = None


class SUserStats(BaseModel):
    level: Optional[str] = None
    xp: int
    words_learned: int
    tests_completed: int
    streak_days: int
    achievements: List[SAchievement] = []

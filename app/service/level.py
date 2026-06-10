
from app.db.repo.level import LevelDAO

class LevelService:

    @classmethod
    async def get_levels(cls):
        return await LevelDAO.get_all()
    
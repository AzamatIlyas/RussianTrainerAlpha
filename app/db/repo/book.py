
from app.db.repo.base import BaseDAO
from app.db.models.book import Book
from app.db.db_config import async_session_maker
from app.schema.book import SBookUpdate
from sqlalchemy import update, select


class BookDAO(BaseDAO):
    model = Book

    @classmethod
    async def update_book(cls, id: int, data: SBookUpdate):
        """Update book metadata"""
        async with async_session_maker() as session:
            final_data = data.dict(exclude_unset=True)
            if not final_data:
                return await cls.get_by_id(id)
            
            query = update(cls.model).where(cls.model.id == id).values(**final_data)
            await session.execute(query)
            await session.commit()
            return await cls.get_by_id(id)

    @classmethod
    async def update_file_url(cls, id: int, file_url: str):
        """Update file URL for a book"""
        async with async_session_maker() as session:
            query = update(cls.model).where(cls.model.id == id).values(file_url=file_url)
            await session.execute(query)
            await session.commit()
            return await cls.get_by_id(id)

    @classmethod
    async def update_image_url(cls, id: int, image_url: str):
        """Update image URL for a book"""
        async with async_session_maker() as session:
            query = update(cls.model).where(cls.model.id == id).values(image_url=image_url)
            await session.execute(query)
            await session.commit()
            return await cls.get_by_id(id)

    @classmethod
    async def get_by_id_with_refresh(cls, id: int):
        """Get book by ID with refreshed data"""
        async with async_session_maker() as session:
            obj = await session.get(cls.model, id)
            if obj:
                await session.refresh(obj)
            return obj

    @classmethod
    async def get_by_ids(cls, ids: list[int]):
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.id.in_(ids))
            result = await session.execute(query)
            return result.scalars().all()
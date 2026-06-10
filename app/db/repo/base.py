from app.db.db_config import async_session_maker
from sqlalchemy import select, insert, update, delete


class BaseDAO:
    model = None

    @classmethod
    async def get_all(cls):
        async with async_session_maker() as session:
            query = select(cls.model)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def create(cls, **kwargs):
        async with async_session_maker() as session:
            obj = cls.model(**kwargs)
            session.add(obj)
            await session.flush()
            await session.refresh(obj)
            await session.commit()
            return obj

    @classmethod
    async def get_by_id(cls, id: int):
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.id == id)
            result = await session.execute(query)
            return result.scalars().one_or_none()

    @classmethod
    async def get_user_by_email(cls, email: str):
        async with async_session_maker() as session:
            query = select(cls.model).where(cls.model.email == email)
            result = await session.execute(query)
            return result.scalars().first()
            
    @classmethod
    async def update(cls, id: int, **kwargs):
        async with async_session_maker() as session:
            query = update(cls.model).where(cls.model.id == id).values(**kwargs)
            await session.execute(query)
            await session.commit()

            
    @classmethod
    async def bulk_create(cls, values: list):
        async with async_session_maker() as session:
            query = insert(cls.model).values(values)
            await session.execute(query)
            await session.commit()

    @classmethod
    async def delete_by_id(cls, id: int):
        async with async_session_maker() as session:
            query = delete(cls.model).where(cls.model.id == id)
            await session.execute(query)
            await session.commit()
    

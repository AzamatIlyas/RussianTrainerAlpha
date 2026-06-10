from app.core.settings import settings
from app.db.repo.book import BookDAO
from app.schema.book import SBookRequest, SBookUpdate, SBookCreate
from fastapi import HTTPException
from botocore.exceptions import ClientError


class BookService:
    """Service layer for book operations with R2 file management"""

    @staticmethod
    def _build_image_key_candidates(book_id: int, image_key: str) -> list[str]:
        key = image_key.strip().lstrip("/")
        if not key:
            return []

        if key.startswith(("http://", "https://")):
            return [key]

        candidates = [key]
        if "/" not in key:
            candidates.insert(0, f"books/{book_id}/{key}")

        # keep ordering, remove duplicates
        seen = set()
        unique = []
        for candidate in candidates:
            if candidate not in seen:
                seen.add(candidate)
                unique.append(candidate)
        return unique

    @classmethod
    def _generate_cover_image_url(cls, book_id: int, image_key: str | None) -> str | None:
        if not image_key:
            return None

        candidates = cls._build_image_key_candidates(book_id=book_id, image_key=image_key)
        if not candidates:
            return None

        if candidates[0].startswith(("http://", "https://")):
            return candidates[0]

        for key in candidates:
            try:
                settings.r2.head_object(Bucket=settings.R2_BUCKET_NAME, Key=key)
                return settings.r2.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": settings.R2_BUCKET_NAME, "Key": key},
                    ExpiresIn=900,
                )
            except ClientError:
                continue

        return None

    @classmethod
    async def get_books(cls):
        """Get all books"""
        return await BookDAO.get_all()
    
    @classmethod
    async def get_book(cls, book_id: int):
        """Get book by ID"""
        book = await BookDAO.get_by_id(book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return book
    
    @classmethod
    async def add_book(cls, book: SBookRequest) -> dict:
        """Create a new book record (without file)"""
        try:
            return await BookDAO.create(
                title=book.title,
                author=book.author,
                description=book.description,
                year=book.year
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Ошибка создания книги: {str(e)}")
    
    @classmethod
    async def update_book(cls, book_id: int, book: SBookUpdate):
        """Update book metadata"""
        existing = await cls.get_book(book_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return await BookDAO.update_book(id=book_id, data=book)
    
    @classmethod
    async def update_file_url(cls, book_id: int, file_url: str):
        """Update file URL for a book"""
        existing = await cls.get_book(book_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return await BookDAO.update_file_url(id=book_id, file_url=file_url)

    @classmethod
    async def update_image_url(cls, book_id: int, image_url: str):
        """Update image URL for a book"""
        existing = await cls.get_book(book_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return await BookDAO.update_image_url(id=book_id, image_url=image_url)
    
    @classmethod
    async def delete_book(cls, book_id: int):
        """Delete a book record"""
        existing = await cls.get_book(book_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return await BookDAO.delete_by_id(book_id)

    @classmethod
    async def get_image_urls_bulk(cls, book_ids: list[int]):
        books = await BookDAO.get_by_ids(book_ids)
        
        results = []
        for book in books:
            image_url = cls._generate_cover_image_url(
                book_id=book.id,
                image_key=book.image_url
            )
            results.append({"book_id": book.id, "image_url": image_url})
        
        return {"items": results}

    @classmethod
    async def get_image_url(cls, book_id: int) -> str:
        book = await cls.get_book(book_id)
        image_url = cls._generate_cover_image_url(book_id=book.id, image_key=book.image_url)
        if not image_url:
            raise HTTPException(status_code=404, detail="Изображение обложки не загружено")
        return image_url

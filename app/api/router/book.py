from typing import Optional
import asyncio

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from app.api.dependencies import get_current_user
from app.service.book import BookService
from app.schema.book import SBookRequest, SBookResponse, SBookUpdate, SBookImageUrlsBulkRequest, SBookImageUrlsBulkResponse
from app.core.settings import settings
from app.schema.user import SUserResponse
from botocore.exceptions import ClientError

router = APIRouter(prefix="/book", tags=["books"])

def require_admin(user: SUserResponse):
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Недостаточно прав")


@router.get("/", response_model=list[SBookResponse])
async def get_books():
    """Get all books"""
    return await BookService.get_books()


@router.get("/{book_id}", response_model=SBookResponse)
async def get_book(book_id: int):
    """Get a specific book by ID"""
    return await BookService.get_book(book_id)


@router.post("/upload", response_model=SBookResponse)
async def upload_book(
    title: str = Form(...),
    author: str = Form(...),
    description: Optional[str] = Form(None),
    year: int = Form(...),
    file: Optional[UploadFile] = File(None),
    image: Optional[UploadFile] = File(None),
    user: SUserResponse = Depends(get_current_user),
):
    """
    Upload a book with PDF file and/or cover image to R2 storage
    
    - **title**: Book title
    - **author**: Author name
    - **description**: Optional description
    - **year**: Publication year
    - **file**: PDF file (max 50MB) - optional
    - **image**: Cover image (max 10MB) - optional
    """
    require_admin(user)

    # 1. File validation
    if file and file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Только PDF файлы разрешены")

    if file and file.size and file.size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Файл слишком большой (макс 50MB)")

    # 2. Image validation
    if image:
        allowed_image_types = {"image/jpeg", "image/png", "image/webp", "image/gif"}
        if image.content_type not in allowed_image_types:
            raise HTTPException(
                status_code=400, 
                detail="Поддерживаемые форматы: JPEG, PNG, WebP, GIF"
            )
        
        if image.size and image.size > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Изображение слишком большое (макс 10MB)")

    # 3. Create book record in DB
    book = await BookService.add_book(
        SBookRequest(title=title, author=author, description=description, year=year)
    )

    # 4. Upload PDF file to R2 if provided
    if file:
        file_url = f"books/{book.id}/file.pdf"
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: settings.r2.upload_fileobj(
                    file.file,
                    settings.R2_BUCKET_NAME,
                    file_url,
                    ExtraArgs={"ContentType": "application/pdf"},
                ),
            )
            await BookService.update_file_url(book_id=book.id, file_url=file_url)
        except Exception as e:
            # Rollback: delete DB record if R2 upload fails
            await BookService.delete_book(book.id)
            raise HTTPException(
                status_code=500, 
                detail=f"Ошибка загрузки файла в R2: {str(e)}"
            )

    # 5. Upload cover image to R2 if provided
    if image:
        image_extension = image.filename.split(".")[-1] if image.filename else "jpg"
        image_url = f"books/{book.id}/cover.{image_extension}"
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: settings.r2.upload_fileobj(
                    image.file,
                    settings.R2_BUCKET_NAME,
                    image_url,
                    ExtraArgs={"ContentType": image.content_type},
                ),
            )
            await BookService.update_image_url(book_id=book.id, image_url=image_url)
        except Exception as e:
            raise HTTPException(
                status_code=500, 
                detail=f"Ошибка загрузки изображения в R2: {str(e)}"
            )

    return await BookService.get_book(book.id)


@router.get("/{book_id}/download")
async def download_book(
    book_id: int,
    user: SUserResponse = Depends(get_current_user)
):
    """
    Generate a presigned download URL for a book PDF
    
    Returns a temporary URL (valid for 15 minutes) to download the file
    """
    book = await BookService.get_book(book_id)
    
    if not book.file_url:
        raise HTTPException(
            status_code=404, 
            detail="Файл книги не загружен"
        )

    url = settings.r2.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.R2_BUCKET_NAME, "Key": book.file_url},
        ExpiresIn=900,  # 15 minutes
    )
    return {"download_url": url}


@router.get("/{book_id}/image-url")
async def get_image_url(
    book_id: int,
    user: SUserResponse = Depends(get_current_user)
):
    """
    Generate a presigned URL for a book cover image
    
    Returns a temporary URL (valid for 15 minutes) to download the image
    """
    url = await BookService.get_image_url(book_id=book_id)
    return {"image_url": url}


@router.post("/image-urls/bulk", response_model=SBookImageUrlsBulkResponse)
async def get_image_urls_bulk(
    payload: SBookImageUrlsBulkRequest,
    user: SUserResponse = Depends(get_current_user)
):
    """
    Generate presigned URLs for multiple book cover images
    
    Returns a list of temporary URLs (valid for 15 minutes) to download the images
    """
    return await BookService.get_image_urls_bulk(book_ids=payload.book_ids)


@router.post("/{book_id}/upload-image")
async def upload_book_image(
    book_id: int,
    image: UploadFile = File(...),
    user: SUserResponse = Depends(get_current_user),
):
    """
    Upload or update cover image for an existing book
    
    - **book_id**: ID of the book
    - **image**: Cover image file (max 10MB, formats: JPEG, PNG, WebP, GIF)
    """
    require_admin(user)

    # Verify book exists
    book = await BookService.get_book(book_id)
    
    # Image validation
    allowed_image_types = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    if image.content_type not in allowed_image_types:
        raise HTTPException(
            status_code=400, 
            detail="Поддерживаемые форматы: JPEG, PNG, WebP, GIF"
        )
    
    if image.size and image.size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Изображение слишком большое (макс 10MB)")

    # Upload to R2
    image_extension = image.filename.split(".")[-1] if image.filename else "jpg"
    image_url = f"books/{book_id}/cover.{image_extension}"
    
    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: settings.r2.upload_fileobj(
                image.file,
                settings.R2_BUCKET_NAME,
                image_url,
                ExtraArgs={"ContentType": image.content_type},
            ),
        )
        updated_book = await BookService.update_image_url(book_id=book_id, image_url=image_url)
        return updated_book
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка загрузки изображения в R2: {str(e)}"
        )


@router.patch("/{book_id}", response_model=SBookResponse)
async def update_book(
    book_id: int,
    book_data: SBookUpdate,
    user: SUserResponse = Depends(get_current_user)
):
    """
    Update book metadata (title, author, description, year, image_url)
    """
    require_admin(user)
    return await BookService.update_book(book_id, book_data)


@router.delete("/{book_id}")
async def delete_book(
    book_id: int,
    user: SUserResponse = Depends(get_current_user)
):
    """
    Delete a book and its files (PDF and image) from R2 storage
    """
    require_admin(user)
    book = await BookService.get_book(book_id)

    # Delete PDF file from R2 if it exists
    if book.file_url:
        try:
            settings.r2.head_object(Bucket=settings.R2_BUCKET_NAME, Key=book.file_url)
            settings.r2.delete_object(Bucket=settings.R2_BUCKET_NAME, Key=book.file_url)
        except ClientError:
            # Log warning but continue with deletion
            pass

    # Delete image from R2 if it exists
    if book.image_url:
        try:
            settings.r2.head_object(Bucket=settings.R2_BUCKET_NAME, Key=book.image_url)
            settings.r2.delete_object(Bucket=settings.R2_BUCKET_NAME, Key=book.image_url)
        except ClientError:
            # Log warning but continue with deletion
            pass

    # Delete from database
    await BookService.delete_book(book_id)
    return {"message": "Книга и её файлы удалены"}

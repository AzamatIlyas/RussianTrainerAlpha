from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SBookCreate(BaseModel):
    """Schema for creating a book without file"""
    title: str
    author: str
    description: Optional[str] = None
    year: int
    image_url: Optional[str] = None


class SBookRequest(BaseModel):
    """Schema for metadata in multipart form submission"""
    title: str
    author: str
    description: Optional[str] = None
    year: int
    image_url: Optional[str] = None


class SBookUpdate(BaseModel):
    """Schema for updating book metadata"""
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None
    year: Optional[int] = None
    image_url: Optional[str] = None


class SBookResponse(BaseModel):
    """Schema for book response"""
    id: int
    title: str
    author: str
    description: Optional[str]
    year: int
    file_url: Optional[str]
    image_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class SBookImageUrlsBulkRequest(BaseModel):
    book_ids: List[int]

class SBookImageUrlItem(BaseModel):
    book_id: int
    image_url: Optional[str] = None

class SBookImageUrlsBulkResponse(BaseModel):
    items: List[SBookImageUrlItem]
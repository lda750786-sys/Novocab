from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from app.models.novel import DifficultyLevel


class NovelBase(BaseModel):
    """Base novel schema."""
    title: str
    author: Optional[str] = None
    language: str = "en"
    difficulty_level: DifficultyLevel = DifficultyLevel.B1
    description: Optional[str] = None
    cover_image_url: Optional[str] = None


class NovelCreate(NovelBase):
    """Novel creation schema."""
    pass


class ChapterBase(BaseModel):
    """Base chapter schema."""
    chapter_number: int
    title: str
    content: str


class ChapterCreate(ChapterBase):
    """Chapter creation schema."""
    pass


class ChapterResponse(ChapterBase):
    """Chapter response schema."""
    id: int
    novel_id: int
    word_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class NovelResponse(NovelBase):
    """Novel response schema."""
    id: int
    word_count: int
    created_at: datetime
    updated_at: datetime
    chapters: List[ChapterResponse] = []
    
    class Config:
        from_attributes = True


class NovelListResponse(BaseModel):
    """Novel list response (without chapters)."""
    id: int
    title: str
    author: Optional[str] = None
    language: str
    difficulty_level: DifficultyLevel
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    word_count: int
    
    class Config:
        from_attributes = True

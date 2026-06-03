from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class NovelBase(BaseModel):
    """Base novel schema."""
    title: str
    exam_type: Optional[str] = None
    genre: Optional[str] = None
    language: str = "en"


class NovelCreate(NovelBase):
    """Novel creation schema."""
    pass


class NovelResponse(NovelBase):
    """Novel response schema."""
    id: int
    word_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NovelListResponse(BaseModel):
    """Novel list response (without chapters)."""
    id: int
    title: str
    exam_type: Optional[str] = None
    genre: Optional[str] = None
    language: str
    word_count: int
    chapter_count: int = 0

    class Config:
        from_attributes = True


class ChapterWordSchema(BaseModel):
    """Word within a chapter."""
    english: str
    chinese: str
    phonetic: Optional[str] = None
    part_of_speech: Optional[str] = None


class ParagraphSchema(BaseModel):
    """Paragraph with Chinese and English text."""
    chinese: str
    english: str


class ChapterBase(BaseModel):
    """Base chapter schema."""
    chapter_number: int
    title: str
    content_en: str
    content_zh: str
    words: List[ChapterWordSchema] = []
    paragraphs: List[ParagraphSchema] = []


class ChapterCreate(ChapterBase):
    """Chapter creation schema."""
    pass


class ChapterResponse(BaseModel):
    """Chapter response schema."""
    id: int
    novel_id: int
    chapter_number: int
    title: str
    content_en: str
    content_zh: str
    word_count: int
    words: List[ChapterWordSchema] = []
    paragraphs: List[ParagraphSchema] = []
    created_at: datetime

    class Config:
        from_attributes = True


class NovelWithChaptersResponse(NovelResponse):
    """Novel with chapters."""
    chapters: List[ChapterResponse] = []

    class Config:
        from_attributes = True
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Index, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class DifficultyLevel(str, enum.Enum):
    """Difficulty levels for novels."""
    A1 = "A1"  # Beginner
    A2 = "A2"
    B1 = "B1"  # Intermediate
    B2 = "B2"
    C1 = "C1"  # Advanced
    C2 = "C2"


class Novel(Base):
    """Novel model."""
    __tablename__ = "novels"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    author = Column(String)
    language = Column(String, default="en")  # e.g., "en", "zh", "ja"
    exam_type = Column(String, nullable=True)  # cet4, cet8, graduate, toefl, ielts
    genre = Column(String, nullable=True)  # reading, novel, etc.
    difficulty_level = Column(Enum(DifficultyLevel), default=DifficultyLevel.B1)
    description = Column(Text)
    cover_image_url = Column(String, nullable=True)
    word_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    chapters = relationship("Chapter", back_populates="novel", cascade="all, delete-orphan")


class Chapter(Base):
    """Chapter model."""
    __tablename__ = "chapters"
    __table_args__ = (
        Index("ix_chapters_novel_chapter", "novel_id", "chapter_number", unique=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False, index=True)
    chapter_number = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    content_en = Column(Text, nullable=False)  # English content with **bold** words
    content_zh = Column(Text, nullable=False)  # Chinese translation
    paragraphs = Column(JSON, nullable=True)  # [{"en": "...", "zh": "..."}]
    word_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    novel = relationship("Novel", back_populates="chapters")
    words = relationship("ChapterWord", back_populates="chapter", cascade="all, delete-orphan")

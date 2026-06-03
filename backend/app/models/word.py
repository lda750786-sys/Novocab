from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Enum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class PartOfSpeech(str, enum.Enum):
    """Parts of speech."""
    NOUN = "noun"
    VERB = "verb"
    ADJECTIVE = "adjective"
    ADVERB = "adverb"
    PREPOSITION = "preposition"
    CONJUNCTION = "conjunction"
    PRONOUN = "pronoun"
    INTERJECTION = "interjection"
    OTHER = "other"


class Word(Base):
    """Word model - stores word definitions."""
    __tablename__ = "words"
    __table_args__ = (
        Index("ix_words_word_language", "word", "language", unique=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String, nullable=False, index=True)
    language = Column(String, default="en")
    part_of_speech = Column(Enum(PartOfSpeech), default=PartOfSpeech.OTHER)
    definition_json = Column(JSON, nullable=True)
    word_frequency_rank = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    chapters = relationship("ChapterWord", back_populates="word")


class ChapterWord(Base):
    """Links words to chapters with chapter-specific data (translation, phonetic)."""
    __tablename__ = "chapter_words"
    __table_args__ = (
        Index("ix_chapter_words_unique", "chapter_id", "word_id", unique=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=False, index=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, index=True)
    chinese = Column(String, nullable=False)  # 中文翻译
    phonetic = Column(String, nullable=True)  # 音标
    part_of_speech = Column(String, nullable=True)  # 词性简写，如 "n.", "v.", "adj."
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    chapter = relationship("Chapter", back_populates="words")
    word = relationship("Word", back_populates="chapters")


class WordOccurrence(Base):
    """Track where words appear in chapters."""
    __tablename__ = "word_occurrences"

    id = Column(Integer, primary_key=True, index=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=False, index=True)
    position_in_text = Column(Integer, nullable=False)
    context_snippet = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
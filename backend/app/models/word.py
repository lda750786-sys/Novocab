from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Enum, Index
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
    """Word model."""
    __tablename__ = "words"
    __table_args__ = (
        Index("ix_words_word_language", "word", "language", unique=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String, nullable=False, index=True)
    language = Column(String, default="en")
    part_of_speech = Column(Enum(PartOfSpeech), default=PartOfSpeech.OTHER)
    definition_json = Column(JSON, nullable=True)  # {
                                                     #   "definitions": ["定义1", "定义2"],
                                                     #   "examples": ["例句1", "例句2"],
                                                     #   "pronunciation": "ɪɡˈzæmpəl"
                                                     # }
    word_frequency_rank = Column(Integer, nullable=True)  # Lower is more frequent
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class WordOccurrence(Base):
    """Track where words appear in chapters."""
    __tablename__ = "word_occurrences"

    id = Column(Integer, primary_key=True, index=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=False, index=True)
    position_in_text = Column(Integer, nullable=False)  # Character position
    context_snippet = Column(Text)  # 20 words around the word
    created_at = Column(DateTime, server_default=func.now())

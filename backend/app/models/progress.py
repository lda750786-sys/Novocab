from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum, Float, Index
from sqlalchemy.sql import func
import enum
from app.db.base import Base


class VocabularyStatus(str, enum.Enum):
    """Learning status of vocabulary."""
    LEARNING = "learning"
    FAMILIAR = "familiar"
    MASTERED = "mastered"


class UserVocabulary(Base):
    """User's vocabulary collection with spaced repetition."""
    __tablename__ = "user_vocabularies"
    __table_args__ = (
        Index("ix_user_vocab_user_word", "user_id", "word_id", unique=True),
        Index("ix_user_vocab_next_review", "user_id", "next_review_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, index=True)
    status = Column(Enum(VocabularyStatus), default=VocabularyStatus.LEARNING)
    times_seen = Column(Integer, default=1)
    times_in_quiz = Column(Integer, default=0)
    times_correct = Column(Integer, default=0)

    # Spaced repetition fields
    review_interval = Column(Integer, default=1)  # Days until next review
    ease_factor = Column(Float, default=2.5)  # SM-2 ease factor (min 1.3)
    consecutive_correct = Column(Integer, default=0)  # Consecutive correct answers
    next_review_at = Column(DateTime, nullable=True, index=True)  # When to review next

    last_seen_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ReadingProgress(Base):
    """Track user's reading progress."""
    __tablename__ = "reading_progress"
    __table_args__ = (
        Index("ix_reading_progress_user_novel", "user_id", "novel_id", unique=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False, index=True)
    last_chapter_read = Column(Integer, default=0)
    percent_complete = Column(Float, default=0.0)
    last_read_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    total_reading_time = Column(Integer, default=0)  # in seconds
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ChapterStats(Base):
    """Track user's stats per chapter - paragraph count, vocab count, accuracy."""
    __tablename__ = "chapter_stats"
    __table_args__ = (
        Index("ix_chapter_stats_user_chapter", "user_id", "novel_id", "chapter_id", unique=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False, index=True)
    chapter_id = Column(Integer, nullable=False)
    paragraph_count = Column(Integer, default=0)
    vocab_count = Column(Integer, default=0)
    accuracy = Column(Integer, nullable=True)  # Last practice accuracy (0-100)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

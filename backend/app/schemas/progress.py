from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.progress import VocabularyStatus


class UserVocabularyBase(BaseModel):
    """Base user vocabulary schema."""
    status: VocabularyStatus = VocabularyStatus.LEARNING


class UserVocabularyCreate(BaseModel):
    """User vocabulary creation schema."""
    word_id: int
    status: VocabularyStatus = VocabularyStatus.LEARNING


class UserVocabularyUpdate(BaseModel):
    """User vocabulary update schema."""
    status: Optional[VocabularyStatus] = None
    times_seen: Optional[int] = None


class UserVocabularyResponse(BaseModel):
    """User vocabulary response schema."""
    id: int
    user_id: int
    word_id: int
    status: VocabularyStatus
    times_seen: int
    times_in_quiz: int
    times_correct: int
    review_interval: int
    ease_factor: float
    consecutive_correct: int
    next_review_at: Optional[datetime] = None
    last_seen_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# Review schemas
class ReviewSubmit(BaseModel):
    """Submit a review result."""
    quality: int  # 0-5, 0=完全忘记, 1-2=困难, 3=一般, 4-5=简单


class DueReviewItem(BaseModel):
    """A word due for review."""
    vocab_id: int
    word_id: int
    word: str
    pronunciation: Optional[str] = None
    definitions: List[str]
    examples: List[str]
    status: VocabularyStatus
    times_seen: int
    context_snippet: Optional[str] = None  # Sentence from the novel


class ReviewStats(BaseModel):
    """Review statistics."""
    total_words: int
    due_count: int
    learning_count: int
    familiar_count: int
    mastered_count: int
    today_reviewed: int
    today_correct: int
    overall_correct_rate: float


class ReadingProgressResponse(BaseModel):
    """Reading progress response schema."""
    id: int
    user_id: int
    novel_id: int
    last_chapter_read: int
    percent_complete: float
    last_read_at: datetime
    total_reading_time: int
    
    class Config:
        from_attributes = True


class ReadingProgressUpdate(BaseModel):
    """Reading progress update schema."""
    last_chapter_read: Optional[int] = None
    percent_complete: Optional[float] = None
    total_reading_time: Optional[int] = None

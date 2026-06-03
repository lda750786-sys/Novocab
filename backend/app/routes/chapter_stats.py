from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.db.database import get_db
from app.models import ChapterStats
from app.models.user import User
from app.routes.auth import get_current_user

router = APIRouter(prefix="/users", tags=["chapter-stats"])


class ChapterStatsResponse(BaseModel):
    id: int
    novel_id: int
    chapter_id: int
    paragraph_count: int
    vocab_count: int
    accuracy: Optional[int]

    class Config:
        from_attributes = True


class ChapterStatsUpdate(BaseModel):
    paragraph_count: Optional[int] = None
    vocab_count: Optional[int] = None
    accuracy: Optional[int] = None


@router.get("/me/chapter-stats/{novel_id}/{chapter_id}", response_model=ChapterStatsResponse)
def get_chapter_stats(
    novel_id: int,
    chapter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get stats for a specific chapter."""
    stats = db.query(ChapterStats).filter(
        ChapterStats.user_id == current_user.id,
        ChapterStats.novel_id == novel_id,
        ChapterStats.chapter_id == chapter_id
    ).first()

    if not stats:
        # Return default stats if not found
        return ChapterStatsResponse(
            id=0,
            novel_id=novel_id,
            chapter_id=chapter_id,
            paragraph_count=0,
            vocab_count=0,
            accuracy=None
        )

    return stats


@router.put("/me/chapter-stats/{novel_id}/{chapter_id}", response_model=ChapterStatsResponse)
def update_chapter_stats(
    novel_id: int,
    chapter_id: int,
    data: ChapterStatsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update stats for a specific chapter."""
    stats = db.query(ChapterStats).filter(
        ChapterStats.user_id == current_user.id,
        ChapterStats.novel_id == novel_id,
        ChapterStats.chapter_id == chapter_id
    ).first()

    if not stats:
        # Create new stats record
        stats = ChapterStats(
            user_id=current_user.id,
            novel_id=novel_id,
            chapter_id=chapter_id,
            paragraph_count=data.paragraph_count or 0,
            vocab_count=data.vocab_count or 0,
            accuracy=data.accuracy
        )
        db.add(stats)
    else:
        # Update existing stats
        if data.paragraph_count is not None:
            stats.paragraph_count = data.paragraph_count
        if data.vocab_count is not None:
            stats.vocab_count = data.vocab_count
        if data.accuracy is not None:
            stats.accuracy = data.accuracy

    db.commit()
    db.refresh(stats)
    return stats
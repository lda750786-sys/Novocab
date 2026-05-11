"""Novel service."""
from sqlalchemy.orm import Session
from typing import List
from app.models import Novel, Chapter
from app.schemas import NovelCreate, ChapterCreate
from app.utils.exceptions import NotFoundException


def create_novel(db: Session, novel_create: NovelCreate) -> Novel:
    """Create a new novel."""
    db_novel = Novel(**novel_create.model_dump())
    db.add(db_novel)
    db.commit()
    db.refresh(db_novel)
    return db_novel


def get_novel_by_id(db: Session, novel_id: int) -> Novel:
    """Get novel by ID."""
    novel = db.query(Novel).filter(Novel.id == novel_id).first()
    if not novel:
        raise NotFoundException("Novel not found")
    return novel


def get_all_novels(db: Session, skip: int = 0, limit: int = 50) -> List[Novel]:
    """Get all novels with pagination."""
    return db.query(Novel).offset(skip).limit(limit).all()


def create_chapter(db: Session, novel_id: int, chapter_create: ChapterCreate) -> Chapter:
    """Create a new chapter."""
    novel = get_novel_by_id(db, novel_id)

    db_chapter = Chapter(
        novel_id=novel_id,
        chapter_number=chapter_create.chapter_number,
        title=chapter_create.title,
        content=chapter_create.content,
        word_count=len(chapter_create.content.split())
    )
    db.add(db_chapter)

    # Update novel word count
    novel.word_count += db_chapter.word_count

    db.commit()
    db.refresh(db_chapter)
    return db_chapter


def get_chapter_by_id(db: Session, chapter_id: int) -> Chapter:
    """Get chapter by ID."""
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise NotFoundException("Chapter not found")
    return chapter


def get_chapters_by_novel(db: Session, novel_id: int) -> List[Chapter]:
    """Get all chapters for a novel."""
    return db.query(Chapter).filter(Chapter.novel_id == novel_id).order_by(
        Chapter.chapter_number
    ).all()

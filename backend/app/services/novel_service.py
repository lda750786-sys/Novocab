"""Novel service."""
import re
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.models import Novel, Chapter
from app.models.word import Word, ChapterWord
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


def get_all_novels(db: Session, skip: int = 0, limit: int = 50,
                   exam_type: str = None, genre: str = None) -> List[Novel]:
    """Get all novels with pagination and filters."""
    query = db.query(Novel)
    if exam_type:
        query = query.filter(Novel.exam_type == exam_type)
    if genre:
        query = query.filter(Novel.genre == genre)
    return query.offset(skip).limit(limit).all()


def create_chapter_with_words(db: Session, novel_id: int, chapter_create: ChapterCreate) -> Chapter:
    """Create a new chapter with words."""
    novel = get_novel_by_id(db, novel_id)

    # Create chapter
    db_chapter = Chapter(
        novel_id=novel_id,
        chapter_number=chapter_create.chapter_number,
        title=chapter_create.title,
        content_en=chapter_create.content_en,
        content_zh=chapter_create.content_zh,
        paragraphs=[p.model_dump() for p in chapter_create.paragraphs] if chapter_create.paragraphs else None,
        word_count=len(chapter_create.words)
    )
    db.add(db_chapter)
    db.flush()  # Get chapter.id

    # Process words
    for word_data in chapter_create.words:
        # Find or create word
        word_text = word_data.english.lower()
        db_word = db.query(Word).filter(
            Word.word == word_text,
            Word.language == "en"
        ).first()

        if not db_word:
            db_word = Word(
                word=word_text,
                language="en"
            )
            db.add(db_word)
            db.flush()

        # Create chapter-word association
        chapter_word = ChapterWord(
            chapter_id=db_chapter.id,
            word_id=db_word.id,
            chinese=word_data.chinese,
            phonetic=word_data.phonetic,
            part_of_speech=word_data.part_of_speech
        )
        db.add(chapter_word)

    db.commit()
    db.refresh(db_chapter)
    return db_chapter


def create_chapter(db: Session, novel_id: int, chapter_create: ChapterCreate) -> Chapter:
    """Create a new chapter (legacy, without words)."""
    return create_chapter_with_words(db, novel_id, chapter_create)


def get_chapter_by_id(db: Session, chapter_id: int) -> Chapter:
    """Get chapter by ID with words."""
    chapter = db.query(Chapter).options(
        joinedload(Chapter.words).joinedload(ChapterWord.word)
    ).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise NotFoundException("Chapter not found")
    return chapter


def get_chapters_by_novel(db: Session, novel_id: int) -> List[Chapter]:
    """Get all chapters for a novel."""
    return db.query(Chapter).filter(
        Chapter.novel_id == novel_id
    ).order_by(Chapter.chapter_number).all()


def get_chapter_with_words(db: Session, chapter_id: int):
    """Get chapter with its words loaded."""
    return db.query(Chapter).options(
        joinedload(Chapter.words).joinedload(ChapterWord.word)
    ).filter(Chapter.id == chapter_id).first()
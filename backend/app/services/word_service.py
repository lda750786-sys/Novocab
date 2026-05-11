"""Word processing service."""
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models import Word, WordOccurrence
from app.schemas import WordCreate
from app.utils.exceptions import NotFoundException


def get_or_create_word(db: Session, word_create: WordCreate) -> Word:
    """Get existing word or create new one."""
    existing_word = db.query(Word).filter(
        (Word.word == word_create.word) & (Word.language == word_create.language)
    ).first()
    
    if existing_word:
        return existing_word
    
    db_word = Word(**word_create.dict())
    db.add(db_word)
    db.commit()
    db.refresh(db_word)
    return db_word


def get_word_by_id(db: Session, word_id: int) -> Word:
    """Get word by ID."""
    word = db.query(Word).filter(Word.id == word_id).first()
    if not word:
        raise NotFoundException("Word not found")
    return word


def search_words(db: Session, query: str, language: str = "en", limit: int = 10) -> List[Word]:
    """Search words by name."""
    return db.query(Word).filter(
        (Word.word.ilike(f"%{query}%")) & (Word.language == language)
    ).limit(limit).all()


def add_word_occurrence(
    db: Session,
    word_id: int,
    chapter_id: int,
    position_in_text: int,
    context_snippet: str
) -> WordOccurrence:
    """Add word occurrence record."""
    occurrence = WordOccurrence(
        word_id=word_id,
        chapter_id=chapter_id,
        position_in_text=position_in_text,
        context_snippet=context_snippet
    )
    db.add(occurrence)
    db.commit()
    db.refresh(occurrence)
    return occurrence


def get_word_occurrences_in_chapter(db: Session, chapter_id: int) -> List[WordOccurrence]:
    """Get all word occurrences in a chapter."""
    return db.query(WordOccurrence).filter(
        WordOccurrence.chapter_id == chapter_id
    ).all()

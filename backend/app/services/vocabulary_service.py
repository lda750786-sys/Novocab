"""Vocabulary service."""
from sqlalchemy.orm import Session
from typing import List
from app.models import UserVocabulary, ReadingProgress, VocabularyStatus
from app.schemas import UserVocabularyCreate, UserVocabularyUpdate, ReadingProgressUpdate
from app.utils.exceptions import NotFoundException, ConflictException


def add_to_vocabulary(
    db: Session,
    user_id: int,
    word_id: int,
    status: VocabularyStatus = VocabularyStatus.LEARNING
) -> UserVocabulary:
    """Add word to user's vocabulary."""
    existing = db.query(UserVocabulary).filter(
        (UserVocabulary.user_id == user_id) & (UserVocabulary.word_id == word_id)
    ).first()

    if existing:
        raise ConflictException("Word already in vocabulary")

    vocab = UserVocabulary(
        user_id=user_id,
        word_id=word_id,
        status=status
    )
    db.add(vocab)
    db.commit()
    db.refresh(vocab)
    return vocab


def get_user_vocabulary(
    db: Session,
    user_id: int,
    status: str = None,
    skip: int = 0,
    limit: int = 100
) -> List[UserVocabulary]:
    """Get user's vocabulary with optional status filter."""
    query = db.query(UserVocabulary).filter(UserVocabulary.user_id == user_id)

    if status:
        query = query.filter(UserVocabulary.status == status)

    return query.offset(skip).limit(limit).all()


def update_vocabulary_item(
    db: Session,
    vocab_id: int,
    user_id: int,
    update: UserVocabularyUpdate
) -> UserVocabulary:
    """Update vocabulary item."""
    vocab = db.query(UserVocabulary).filter(
        UserVocabulary.id == vocab_id,
        UserVocabulary.user_id == user_id
    ).first()
    if not vocab:
        raise NotFoundException("Vocabulary item not found")

    update_data = update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(vocab, key, value)

    db.commit()
    db.refresh(vocab)
    return vocab


def remove_from_vocabulary(db: Session, vocab_id: int, user_id: int) -> None:
    """Remove word from user's vocabulary."""
    vocab = db.query(UserVocabulary).filter(
        UserVocabulary.id == vocab_id,
        UserVocabulary.user_id == user_id
    ).first()
    if not vocab:
        raise NotFoundException("Vocabulary item not found")

    db.delete(vocab)
    db.commit()


def get_or_create_reading_progress(
    db: Session,
    user_id: int,
    novel_id: int
) -> ReadingProgress:
    """Get or create reading progress record."""
    progress = db.query(ReadingProgress).filter(
        (ReadingProgress.user_id == user_id) & (ReadingProgress.novel_id == novel_id)
    ).first()

    if not progress:
        progress = ReadingProgress(user_id=user_id, novel_id=novel_id)
        db.add(progress)
        db.commit()
        db.refresh(progress)

    return progress


def update_reading_progress(
    db: Session,
    user_id: int,
    novel_id: int,
    update: ReadingProgressUpdate
) -> ReadingProgress:
    """Update reading progress."""
    progress = get_or_create_reading_progress(db, user_id, novel_id)

    update_data = update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(progress, key, value)

    db.commit()
    db.refresh(progress)
    return progress

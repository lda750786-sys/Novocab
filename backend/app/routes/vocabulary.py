"""Vocabulary routes."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas import UserVocabularyResponse, UserVocabularyCreate, UserVocabularyUpdate, ReadingProgressResponse, ReadingProgressUpdate
from app.services import vocabulary_service
from app.utils.security import verify_token
from app.utils.exceptions import APIException
from fastapi import Header

router = APIRouter(prefix="/users", tags=["vocabulary"])


def get_current_user(authorization: str = Header(None)) -> int:
    """Get current user ID from JWT token."""
    if not authorization:
        raise APIException(401, "Missing authorization header")

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise APIException(401, "Invalid authorization scheme")
        user_id = verify_token(token, token_type="access")
        return user_id
    except ValueError:
        raise APIException(401, "Invalid authorization header")
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(401, "Invalid token")


@router.post("/{user_id}/vocabulary", response_model=UserVocabularyResponse, status_code=status.HTTP_201_CREATED)
async def add_vocabulary(
    user_id: int,
    vocab_create: UserVocabularyCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Add word to user's vocabulary."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        vocab = vocabulary_service.add_to_vocabulary(
            db, user_id, vocab_create.word_id, vocab_create.status
        )
        return vocab
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{user_id}/vocabulary", response_model=List[UserVocabularyResponse])
async def get_vocabulary(
    user_id: int,
    status: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Get user's vocabulary."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        vocab = vocabulary_service.get_user_vocabulary(
            db, user_id, status, skip, limit
        )
        return vocab
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.patch("/{user_id}/vocabulary/{vocab_id}", response_model=UserVocabularyResponse)
async def update_vocabulary(
    user_id: int,
    vocab_id: int,
    update: UserVocabularyUpdate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Update vocabulary item."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        vocab = vocabulary_service.update_vocabulary_item(db, vocab_id, user_id, update)
        return vocab
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.delete("/{user_id}/vocabulary/{vocab_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vocabulary(
    user_id: int,
    vocab_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Remove word from vocabulary."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        vocabulary_service.remove_from_vocabulary(db, vocab_id, user_id)
        return None
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{user_id}/reading-progress/{novel_id}", response_model=ReadingProgressResponse)
async def get_reading_progress(
    user_id: int,
    novel_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Get reading progress for a novel."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        progress = vocabulary_service.get_or_create_reading_progress(db, user_id, novel_id)
        return progress
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.patch("/{user_id}/reading-progress/{novel_id}", response_model=ReadingProgressResponse)
async def update_reading_progress(
    user_id: int,
    novel_id: int,
    update: ReadingProgressUpdate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Update reading progress."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        progress = vocabulary_service.update_reading_progress(db, user_id, novel_id, update)
        return progress
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))

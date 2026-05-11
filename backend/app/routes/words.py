"""Word routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas import WordResponse
from app.services import word_service
from app.utils.exceptions import APIException

router = APIRouter(prefix="/words", tags=["words"])


@router.get("/search", response_model=List[WordResponse])
async def search_words(q: str, language: str = "en", limit: int = 10, db: Session = Depends(get_db)):
    """Search words by query string."""
    try:
        if not q or len(q) < 1:
            raise APIException(400, "Search query must not be empty")
        words = word_service.search_words(db, q, language, limit)
        return words
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{word_id}", response_model=WordResponse)
async def get_word(word_id: int, db: Session = Depends(get_db)):
    """Get word by ID."""
    try:
        word = word_service.get_word_by_id(db, word_id)
        return word
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))

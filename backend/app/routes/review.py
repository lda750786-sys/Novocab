"""Review routes with spaced repetition."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas.progress import ReviewSubmit, DueReviewItem, ReviewStats
from app.services import review_service
from app.utils.security import verify_token
from app.utils.exceptions import APIException
from fastapi import Header

router = APIRouter(prefix="/users", tags=["review"])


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


@router.get("/{user_id}/reviews/due", response_model=List[DueReviewItem])
async def get_due_reviews(
    user_id: int,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Get words due for review."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        reviews = review_service.get_due_reviews(db, user_id, limit)
        return reviews
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("/{user_id}/reviews/{vocab_id}")
async def submit_review(
    user_id: int,
    vocab_id: int,
    review: ReviewSubmit,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Submit a review result."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        if review.quality < 0 or review.quality > 5:
            raise APIException(400, "Quality must be between 0 and 5")

        vocab, word = review_service.submit_review(db, vocab_id, user_id, review.quality)

        return {
            "message": "Review submitted",
            "vocab_id": vocab.id,
            "next_review_at": vocab.next_review_at.isoformat() if vocab.next_review_at else None,
            "review_interval": vocab.review_interval,
            "status": vocab.status.value,
            "word": word.word
        }
    except ValueError as e:
        raise APIException(404, str(e))
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{user_id}/reviews/stats", response_model=ReviewStats)
async def get_review_stats(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    """Get review statistics."""
    try:
        if current_user != user_id:
            raise APIException(403, "Forbidden")

        stats = review_service.get_review_stats(db, user_id)
        return stats
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))

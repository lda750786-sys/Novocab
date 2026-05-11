"""Authentication routes."""
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas import UserCreate, UserResponse, UserLogin, TokenResponse
from app.services import auth_service
from app.utils.security import create_access_token, create_refresh_token, verify_token
from app.utils.exceptions import APIException

router = APIRouter(prefix="/auth", tags=["authentication"])


class RefreshTokenRequest(BaseModel):
    """Refresh token request body."""
    refresh_token: str


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_create: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    try:
        user = auth_service.create_user(db, user_create)
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("/login", response_model=TokenResponse)
async def login(login: UserLogin, db: Session = Depends(get_db)):
    """Login user."""
    try:
        user = auth_service.authenticate_user(db, login)
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest):
    """Refresh access token."""
    try:
        user_id = verify_token(request.refresh_token, token_type="refresh")
        access_token = create_access_token(user_id)
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))

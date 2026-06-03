"""Authentication service."""
from sqlalchemy.orm import Session
from app.models import User
from app.schemas import UserCreate, UserLogin
from app.utils.security import hash_password, verify_password
from app.utils.exceptions import ConflictException, UnauthorizedException


def create_user(db: Session, user_create: UserCreate) -> User:
    """Create a new user."""
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.email == user_create.email) | (User.username == user_create.username)
    ).first()

    if existing_user:
        raise ConflictException("Email or username already registered")

    # Create user
    hashed_password = hash_password(user_create.password)
    db_user = User(
        email=user_create.email,
        username=user_create.username,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
    db_user = User(
        email=user_create.email,
        username=user_create.username,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str) -> User:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> User:
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def authenticate_user(db: Session, login: UserLogin) -> User:
    """Authenticate user with email and password."""
    user = get_user_by_email(db, login.email)
    if not user or not verify_password(login.password, user.hashed_password):
        raise UnauthorizedException("Invalid credentials")
    if not user.is_active:
        raise UnauthorizedException("User account is disabled")
    return user

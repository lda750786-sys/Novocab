"""Novel routes."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas import NovelCreate, NovelResponse, NovelListResponse, ChapterCreate, ChapterResponse
from app.services import novel_service
from app.utils.exceptions import APIException

router = APIRouter(prefix="/novels", tags=["novels"])


@router.get("", response_model=List[NovelListResponse])
async def list_novels(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """Get all novels."""
    try:
        novels = novel_service.get_all_novels(db, skip=skip, limit=limit)
        return novels
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("", response_model=NovelResponse, status_code=status.HTTP_201_CREATED)
async def create_novel(novel_create: NovelCreate, db: Session = Depends(get_db)):
    """Create a new novel."""
    try:
        novel = novel_service.create_novel(db, novel_create)
        return novel
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{novel_id}", response_model=NovelResponse)
async def get_novel(novel_id: int, db: Session = Depends(get_db)):
    """Get novel by ID with all chapters."""
    try:
        novel = novel_service.get_novel_by_id(db, novel_id)
        return novel
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("/{novel_id}/chapters", response_model=ChapterResponse, status_code=status.HTTP_201_CREATED)
async def create_chapter(novel_id: int, chapter_create: ChapterCreate, db: Session = Depends(get_db)):
    """Create a new chapter for a novel."""
    try:
        chapter = novel_service.create_chapter(db, novel_id, chapter_create)
        return chapter
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{novel_id}/chapters", response_model=List[ChapterResponse])
async def list_chapters(novel_id: int, db: Session = Depends(get_db)):
    """Get all chapters for a novel."""
    try:
        chapters = novel_service.get_chapters_by_novel(db, novel_id)
        return chapters
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.get("/{novel_id}/chapters/{chapter_id}", response_model=ChapterResponse)
async def get_chapter(novel_id: int, chapter_id: int, db: Session = Depends(get_db)):
    """Get chapter by ID."""
    try:
        chapter = novel_service.get_chapter_by_id(db, chapter_id)
        if chapter.novel_id != novel_id:
            raise APIException(404, "Chapter not found in this novel")
        return chapter
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))

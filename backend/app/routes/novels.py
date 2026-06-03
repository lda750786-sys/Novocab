"""Novel routes."""
from fastapi import APIRouter, Depends, status, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from app.db.database import get_db
from app.schemas import (
    NovelCreate, NovelResponse, NovelListResponse,
    ChapterCreate, ChapterResponse, NovelWithChaptersResponse
)
from app.services import novel_service
from app.utils.exceptions import APIException

router = APIRouter(prefix="/novels", tags=["novels"])


@router.get("", response_model=List[NovelListResponse])
async def list_novels(
    skip: int = 0,
    limit: int = 50,
    exam_type: Optional[str] = None,
    genre: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all novels with optional filters."""
    try:
        novels = novel_service.get_all_novels(
            db, skip=skip, limit=limit, exam_type=exam_type, genre=genre
        )
        # Convert to response format
        result = []
        for n in novels:
            result.append(NovelListResponse(
                id=n.id,
                title=n.title,
                exam_type=n.exam_type,
                genre=n.genre,
                language=n.language,
                word_count=n.word_count,
                chapter_count=len(n.chapters) if n.chapters else 0
            ))
        return result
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


@router.get("/{novel_id}", response_model=NovelWithChaptersResponse)
async def get_novel(novel_id: int, db: Session = Depends(get_db)):
    """Get novel by ID with all chapters."""
    try:
        novel = novel_service.get_novel_by_id(db, novel_id)
        return novel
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


@router.get("/{novel_id}/chapters/{chapter_id}")
async def get_chapter_with_words(novel_id: int, chapter_id: int, db: Session = Depends(get_db)):
    """Get chapter by ID with words."""
    try:
        chapter = novel_service.get_chapter_by_id(db, chapter_id)
        if chapter.novel_id != novel_id:
            raise APIException(404, "Chapter not found in this novel")

        # Build response with words
        words = []
        for cw in chapter.words:
            words.append({
                "english": cw.word.word,
                "chinese": cw.chinese,
                "phonetic": cw.phonetic,
                "part_of_speech": cw.part_of_speech
            })

        return {
            "id": chapter.id,
            "novel_id": chapter.novel_id,
            "chapter_number": chapter.chapter_number,
            "title": chapter.title,
            "content_en": chapter.content_en,
            "content_zh": chapter.content_zh,
            "paragraphs": chapter.paragraphs or [],
            "word_count": chapter.word_count,
            "words": words,
            "created_at": chapter.created_at
        }
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("/{novel_id}/chapters", response_model=ChapterResponse, status_code=status.HTTP_201_CREATED)
async def create_chapter(novel_id: int, chapter_create: ChapterCreate, db: Session = Depends(get_db)):
    """Create a new chapter for a novel."""
    try:
        chapter = novel_service.create_chapter_with_words(db, novel_id, chapter_create)
        return chapter
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        raise APIException(400, str(e))


@router.post("/{novel_id}/upload")
async def upload_chapter_json(novel_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a chapter JSON file."""
    try:
        content = await file.read()
        chapter_data = json.loads(content.decode('utf-8'))

        # Validate required fields
        if 'chapter_number' not in chapter_data:
            return JSONResponse(
                status_code=400,
                content={"error": "Missing chapter_number"}
            )

        # Create chapter directly from dict
        chapter_create = ChapterCreate(**chapter_data)
        chapter = novel_service.create_chapter_with_words(db, novel_id, chapter_create)

        return {"message": "Chapter uploaded successfully", "chapter_id": chapter.id}
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        return JSONResponse(status_code=400, content={"error": str(e)})


@router.post("/upload-novel")
async def upload_novel_json(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a novel_info.json file to create a new novel."""
    try:
        content = await file.read()
        novel_data = json.loads(content.decode('utf-8'))

        # Create novel
        novel_create = NovelCreate(**novel_data)
        novel = novel_service.create_novel(db, novel_create)

        return {"message": "Novel created successfully", "novel_id": novel.id}
    except Exception as e:
        if isinstance(e, APIException):
            raise e
        return JSONResponse(status_code=400, content={"error": str(e)})
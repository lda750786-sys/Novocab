from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.word import PartOfSpeech


class WordBase(BaseModel):
    """Base word schema."""
    word: str
    language: str = "en"
    part_of_speech: PartOfSpeech = PartOfSpeech.OTHER


class WordCreate(WordBase):
    """Word creation schema."""
    definition_json: Optional[dict] = None
    word_frequency_rank: Optional[int] = None


class WordResponse(WordBase):
    """Word response schema."""
    id: int
    definition_json: Optional[dict] = None
    word_frequency_rank: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class WordLookupResponse(BaseModel):
    """Word lookup response with context."""
    id: int
    word: str
    part_of_speech: PartOfSpeech
    definition_json: Optional[dict] = None
    examples: Optional[List[str]] = None
    
    class Config:
        from_attributes = True

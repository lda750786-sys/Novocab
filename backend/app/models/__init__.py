"""Models package."""
from app.models.user import User
from app.models.novel import Novel, Chapter, DifficultyLevel
from app.models.word import Word, WordOccurrence, PartOfSpeech
from app.models.progress import UserVocabulary, ReadingProgress, ChapterStats, VocabularyStatus

__all__ = [
    "User",
    "Novel",
    "Chapter",
    "Word",
    "WordOccurrence",
    "UserVocabulary",
    "ReadingProgress",
    "ChapterStats",
    "DifficultyLevel",
    "PartOfSpeech",
    "VocabularyStatus",
]

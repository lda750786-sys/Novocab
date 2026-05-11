"""Models package."""
from app.models.user import User
from app.models.novel import Novel, Chapter, DifficultyLevel
from app.models.word import Word, WordOccurrence, PartOfSpeech
from app.models.progress import UserVocabulary, ReadingProgress, VocabularyStatus

__all__ = [
    "User",
    "Novel",
    "Chapter",
    "Word",
    "WordOccurrence",
    "UserVocabulary",
    "ReadingProgress",
    "DifficultyLevel",
    "PartOfSpeech",
    "VocabularyStatus",
]

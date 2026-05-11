"""Review service with spaced repetition algorithm (SM-2 variant)."""
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.models.progress import UserVocabulary, VocabularyStatus
from app.models.word import Word, WordOccurrence
from app.schemas.progress import DueReviewItem, ReviewStats


# SM-2 interval multipliers based on quality
INTERVAL_MAP = {
    0: 1,   # 完全忘记 - 1天
    1: 1,   # 非常困难 - 1天
    2: 2,   # 困难 - 2天
    3: 4,   # 一般 - 4天
    4: 7,   # 简单 - 7天
    5: 14,  # 非常简单 - 14天
}


def get_due_reviews(db: Session, user_id: int, limit: int = 20) -> List[DueReviewItem]:
    """Get words due for review."""
    now = datetime.utcnow()

    # Get words due for review (next_review_at <= now or NULL)
    query = db.query(UserVocabulary, Word).join(
        Word, UserVocabulary.word_id == Word.id
    ).filter(
        UserVocabulary.user_id == user_id,
        (UserVocabulary.next_review_at == None) |
        (UserVocabulary.next_review_at <= now)
    ).order_by(UserVocabulary.next_review_at.asc().nullslast())

    results = query.limit(limit).all()

    due_items = []
    for vocab, word in results:
        # Get a context snippet if available
        occurrence = db.query(WordOccurrence).filter(
            WordOccurrence.word_id == word.id
        ).first()
        context = occurrence.context_snippet if occurrence else None

        # Parse word definition
        definitions = []
        examples = []
        pronunciation = None
        if word.definition_json:
            definitions = word.definition_json.get("definitions", [])
            examples = word.definition_json.get("examples", [])
            pronunciation = word.definition_json.get("pronunciation")

        due_items.append(DueReviewItem(
            vocab_id=vocab.id,
            word_id=word.id,
            word=word.word,
            pronunciation=pronunciation,
            definitions=definitions,
            examples=examples,
            status=vocab.status,
            times_seen=vocab.times_seen,
            context_snippet=context
        ))

    return due_items


def submit_review(db: Session, vocab_id: int, user_id: int, quality: int) -> Tuple[UserVocabulary, Word]:
    """
    Submit a review result and update spaced repetition data.

    SM-2 Algorithm:
    - quality 0: Complete blackout, reset interval to 1 day
    - quality 1-2: Correct but with difficulty, shorter interval
    - quality 3: Correct with hesitation, normal interval
    - quality 4-5: Perfect recall, longer interval

    Returns updated vocab and word.
    """
    # Get vocabulary item with word
    vocab = db.query(UserVocabulary).filter(
        UserVocabulary.id == vocab_id,
        UserVocabulary.user_id == user_id
    ).first()

    if not vocab:
        raise ValueError("Vocabulary item not found")

    word = db.query(Word).filter(Word.id == vocab.word_id).first()
    if not word:
        raise ValueError("Word not found")

    # Update stats
    vocab.times_in_quiz += 1
    vocab.last_seen_at = datetime.utcnow()

    if quality >= 3:
        vocab.times_correct += 1
        vocab.consecutive_correct += 1
    else:
        vocab.consecutive_correct = 0

    # SM-2 interval calculation
    if quality < 3:
        # Failed review - reset to 1 day
        vocab.review_interval = 1
        vocab.ease_factor = max(1.3, vocab.ease_factor - 0.2)
        vocab.status = VocabularyStatus.LEARNING
    else:
        # Successful review
        base_interval = INTERVAL_MAP.get(quality, 4)

        # Apply ease factor adjustment
        if vocab.consecutive_correct <= 1:
            new_interval = base_interval
        else:
            # Compound interval based on consecutive correct
            new_interval = base_interval * (vocab.ease_factor ** (vocab.consecutive_correct - 1))

        # Cap at 60 days max
        vocab.review_interval = min(int(new_interval), 60)

        # Update ease factor
        vocab.ease_factor = max(1.3, vocab.ease_factor + 0.1 * (quality - 3))

        # Update status based on interval
        if vocab.review_interval >= 30:
            vocab.status = VocabularyStatus.MASTERED
        elif vocab.review_interval >= 7:
            vocab.status = VocabularyStatus.FAMILIAR
        else:
            vocab.status = VocabularyStatus.LEARNING

    # Set next review date
    vocab.next_review_at = datetime.utcnow() + timedelta(days=vocab.review_interval)

    db.commit()
    db.refresh(vocab)

    return vocab, word


def get_review_stats(db: Session, user_id: int) -> ReviewStats:
    """Get review statistics for a user."""
    # Get all vocabulary for user
    vocab_list = db.query(UserVocabulary).filter(
        UserVocabulary.user_id == user_id
    ).all()

    total = len(vocab_list)
    if total == 0:
        return ReviewStats(
            total_words=0,
            due_count=0,
            learning_count=0,
            familiar_count=0,
            mastered_count=0,
            today_reviewed=0,
            today_correct=0,
            overall_correct_rate=0.0
        )

    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    learning = sum(1 for v in vocab_list if v.status == VocabularyStatus.LEARNING)
    familiar = sum(1 for v in vocab_list if v.status == VocabularyStatus.FAMILIAR)
    mastered = sum(1 for v in vocab_list if v.status == VocabularyStatus.MASTERED)
    due = sum(1 for v in vocab_list if v.next_review_at and v.next_review_at <= now)

    today_reviewed = sum(1 for v in vocab_list if v.last_seen_at and v.last_seen_at >= today_start)
    today_correct = sum(1 for v in vocab_list if v.last_seen_at and v.last_seen_at >= today_start and v.times_correct > 0)

    total_quiz = sum(v.times_in_quiz for v in vocab_list)
    total_correct = sum(v.times_correct for v in vocab_list)
    correct_rate = total_correct / total_quiz if total_quiz > 0 else 0.0

    return ReviewStats(
        total_words=total,
        due_count=due,
        learning_count=learning,
        familiar_count=familiar,
        mastered_count=mastered,
        today_reviewed=today_reviewed,
        today_correct=today_correct,
        overall_correct_rate=round(correct_rate * 100, 1)
    )

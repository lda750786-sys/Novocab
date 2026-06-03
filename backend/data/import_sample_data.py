"""Sample data import script."""嗯对的
from app.db.database import SessionLocal, engine
from app.db.base import Base
from app.models import Novel, Chapter, Word, WordOccurrence
from app.models.novel import DifficultyLevel
from app.models.word import PartOfSpeech


def import_sample_data():
    """Import sample novels and words from JSON."""
    # Create all tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Load sample data
        with open("data/sample_novels.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        for novel_data in data["novels"]:
            # Check if novel already exists
            existing_novel = db.query(Novel).filter(
                Novel.title == novel_data["title"]
            ).first()

            if existing_novel:
                print(f"Novel '{novel_data['title']}' already exists, skipping...")
                continue

            # Create novel
            novel = Novel(
                title=novel_data["title"],
                author=novel_data.get("author"),
                language=novel_data.get("language", "en"),
                difficulty_level=DifficultyLevel(novel_data.get("difficulty_level", "B1")),
                description=novel_data.get("description")
            )
            db.add(novel)
            db.flush()  # Get novel.id

            print(f"[OK] Created novel: {novel.title.encode('ascii', 'replace').decode('ascii')}")

            # Create chapters and words
            for chapter_data in novel_data.get("chapters", []):
                content = chapter_data["content"]
                chapter = Chapter(
                    novel_id=novel.id,
                    chapter_number=chapter_data["chapter_number"],
                    title=chapter_data["title"],
                    content_en=content,
                    content_zh="",
                    word_count=len(content.split())
                )
                db.add(chapter)
                db.flush()  # Get chapter.id

                print(f"  [OK] chapter: {chapter.title.encode('ascii', 'replace').decode('ascii')}")

                # Create words and occurrences
                content = chapter_data["content"]
                for word_data in chapter_data.get("words", []):
                    word_text = word_data["word"]

                    # Check if word already exists
                    word = db.query(Word).filter(
                        (Word.word.ilike(word_text)) & (Word.language == "en")
                    ).first()

                    if not word:
                        word = Word(
                            word=word_text,
                            language="en",
                            part_of_speech=PartOfSpeech(word_data.get("pos", "other")),
                            definition_json=word_data.get("definition_json")
                        )
                        db.add(word)
                        db.flush()

                    # Find word position in text
                    pos = content.lower().find(word_text.lower())
                    if pos != -1:
                        # Get context (20 words around)
                        words_list = content.split()
                        word_index = len(content[:pos].split()) - 1
                        start = max(0, word_index - 10)
                        end = min(len(words_list), word_index + 11)
                        context = " ".join(words_list[start:end])

                        occurrence = WordOccurrence(
                            word_id=word.id,
                            chapter_id=chapter.id,
                            position_in_text=pos,
                            context_snippet=context
                        )
                        db.add(occurrence)
                        print(f"    [OK] word: {word_text.encode('ascii', 'replace').decode('ascii')}")

            # Update novel word count
            novel.word_count = sum(len(ch["content"].split()) for ch in novel_data.get("chapters", []))

        db.commit()
        print("\n[OK] Sample data imported successfully!")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error importing data: {str(e)}")
        raise
    finally:
        db.close()


def import_sample_chapter():
    """Import sample chapter with paragraphs format from sample_chapter.json."""
    db = SessionLocal()

    try:
        # Load sample chapter data
        with open("data/sample_chapter.json", "r", encoding="utf-8") as f:
            chapter_data = json.load(f)

        # Check if novel "The Admission Trap" exists, if not create it
        novel = db.query(Novel).filter(Novel.title == "The Admission Trap").first()
        if not novel:
            novel = Novel(
                title="The Admission Trap",
                author="Unknown",
                language="en",
                difficulty_level=DifficultyLevel.B1,
                description="A story about power and admission"
            )
            db.add(novel)
            db.flush()
            print(f"[OK] Created novel: {novel.title}")

        # Check if chapter already exists
        existing_chapter = db.query(Chapter).filter(
            Chapter.novel_id == novel.id,
            Chapter.chapter_number == chapter_data["chapter_number"]
        ).first()

        if existing_chapter:
            print(f"Chapter {chapter_data['chapter_number']} already exists, updating...")
            # Update existing chapter
            existing_chapter.title = chapter_data["title"]
            existing_chapter.paragraphs = chapter_data.get("paragraphs")
            # Build content_en and content_zh from paragraphs
            existing_chapter.content_en = "\n".join([p["english"] for p in chapter_data.get("paragraphs", [])])
            existing_chapter.content_zh = "\n".join([p["chinese"] for p in chapter_data.get("paragraphs", [])])
            existing_chapter.word_count = len(chapter_data.get("words", []))
            db.flush()
            chapter = existing_chapter
        else:
            # Create new chapter
            chapter = Chapter(
                novel_id=novel.id,
                chapter_number=chapter_data["chapter_number"],
                title=chapter_data["title"],
                content_en="\n".join([p["english"] for p in chapter_data.get("paragraphs", [])]),
                content_zh="\n".join([p["chinese"] for p in chapter_data.get("paragraphs", [])]),
                paragraphs=chapter_data.get("paragraphs"),
                word_count=len(chapter_data.get("words", []))
            )
            db.add(chapter)
            db.flush()
            print(f"[OK] Created chapter: {chapter.title}")

        # Import words (skip if already exists)
        for word_data in chapter_data.get("words", []):
            word_text = word_data["english"].lower()

            # Check if word exists
            word = db.query(Word).filter(
                Word.word == word_text,
                Word.language == "en"
            ).first()

            if not word:
                word = Word(
                    word=word_text,
                    language="en",
                    part_of_speech=PartOfSpeech(word_data.get("part_of_speech", "other"))
                )
                db.add(word)
                db.flush()
                print(f"  [OK] word: {word_data['english']}")

            # Link word to chapter via ChapterWord
            from app.models.word import ChapterWord
            existing_link = db.query(ChapterWord).filter(
                ChapterWord.chapter_id == chapter.id,
                ChapterWord.word_id == word.id
            ).first()

            if not existing_link:
                chapter_word = ChapterWord(
                    chapter_id=chapter.id,
                    word_id=word.id,
                    chinese=word_data.get("chinese"),
                    phonetic=word_data.get("phonetic"),
                    part_of_speech=word_data.get("part_of_speech")
                )
                db.add(chapter_word)

        db.commit()
        print("\n[OK] Sample chapter imported successfully!")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error importing sample chapter: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import_sample_data()
    import_sample_chapter()

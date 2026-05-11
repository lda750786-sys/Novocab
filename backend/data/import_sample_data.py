"""Sample data import script."""
import json
from sqlalchemy.orm import Session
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
            
            print(f"Created novel: {novel.title}")
            
            # Create chapters and words
            for chapter_data in novel_data.get("chapters", []):
                chapter = Chapter(
                    novel_id=novel.id,
                    chapter_number=chapter_data["chapter_number"],
                    title=chapter_data["title"],
                    content=chapter_data["content"],
                    word_count=len(chapter_data["content"].split())
                )
                db.add(chapter)
                db.flush()  # Get chapter.id
                
                print(f"  Created chapter: {chapter.title}")
                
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
                        print(f"    Added word: {word_text}")
            
            # Update novel word count
            novel.word_count = sum(len(ch["content"].split()) for ch in novel_data.get("chapters", []))
        
        db.commit()
        print("\n✓ Sample data imported successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error importing data: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import_sample_data()

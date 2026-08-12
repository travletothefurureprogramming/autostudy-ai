import genanki
import os
from datetime import datetime
import logging
import random

logger = logging.getLogger(__name__)

class AnkiExporter:
    """Export flashcards to Anki format (.apkg)"""
    
    # Define model with proper ID
    MODEL_ID = 1234567890
    
    @staticmethod
    def create_model():
        """Create Anki card model"""
        return genanki.Model(
            AnkiExporter.MODEL_ID,
            'AutoStudy AI Model',
            fields=[
                {'name': 'Question'},
                {'name': 'Answer'},
            ],
            templates=[
                {
                    'name': 'Card',
                    'qfmt': '<div class="card-front">{{Question}}</div>',
                    'afmt': '''<div class="card-back">
                    <div class="question">{{Question}}</div>
                    <hr>
                    <div class="answer">{{Answer}}</div>
                    </div>'''
                }
            ],
            css='''
            .card {
                font-family: Arial, sans-serif;
                font-size: 18px;
                text-align: center;
                color: #333;
                background-color: #fff;
            }
            
            .card-front {
                color: #2c3e50;
                font-weight: bold;
                font-size: 20px;
                padding: 20px;
            }
            
            .card-back {
                padding: 20px;
            }
            
            .question {
                color: #3498db;
                font-weight: bold;
                margin-bottom: 20px;
                font-size: 18px;
            }
            
            .answer {
                color: #2c3e50;
                font-size: 16px;
                line-height: 1.6;
            }
            '''
        )
    
    @staticmethod
    def export_flashcards(flashcards, filename, deck_name="AutoStudy AI", description=""):
        """
        Export flashcards to Anki .apkg file.
        
        Args:
            flashcards (list): List of flashcard dicts with 'question' and 'answer'
            filename (str): Output file path (should end with .apkg)
            deck_name (str): Anki deck name
            description (str): Deck description
            
        Returns:
            dict: Result with success status and path
        """
        if not flashcards:
            return {"success": False, "error": "Δεν υπάρχουν flashcards για εξαγωγή"}
        
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else ".", exist_ok=True)
            
            # Create model and deck
            model = AnkiExporter.create_model()
            
            # Generate unique deck ID
            deck_id = random.randint(1000000000, 9999999999)
            deck = genanki.Deck(deck_id, deck_name)
            deck.description = description
            
            # Add flashcards
            for i, card in enumerate(flashcards):
                question = str(card.get("question", "")).strip()
                answer = str(card.get("answer", "")).strip()
                
                if not question or not answer:
                    logger.warning(f"Skipping invalid card {i+1}")
                    continue
                
                # Create note
                note = genanki.Note(
                    model=model,
                    fields=[question, answer],
                    tags=["autostudy"]
                )
                
                deck.add_notes([note])
            
            # Create package and write
            package = genanki.Package(deck)
            package.write_to_file(filename)
            
            file_size_kb = os.path.getsize(filename) / 1024
            
            return {
                "success": True,
                "path": filename,
                "filename": os.path.basename(filename),
                "deck_name": deck_name,
                "card_count": len(deck.notes),
                "file_size_kb": round(file_size_kb, 2),
                "message": f"✅ Εξαγωγή επιτυχής! {len(deck.notes)} flashcards"
            }
            
        except Exception as e:
            logger.error(f"Anki export error: {str(e)}")
            return {
                "success": False,
                "error": f"Σφάλμα κατά την εξαγωγή: {str(e)}"
            }
    
    @staticmethod
    def export_study_package(document_name, flashcards, summary, output_path="exports"):
        """
        Export complete study package (summary + flashcards).
        
        Args:
            document_name (str): Name of document
            flashcards (list): List of flashcards
            summary (str): Document summary
            output_path (str): Output directory
            
        Returns:
            dict: Result with file paths
        """
        os.makedirs(output_path, exist_ok=True)
        
        # Sanitize filename
        safe_name = "".join(c for c in document_name if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name[:50]  # Limit length
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Export Anki deck
        anki_filename = os.path.join(output_path, f"{safe_name}_{timestamp}.apkg")
        anki_result = AnkiExporter.export_flashcards(
            flashcards,
            anki_filename,
            deck_name=safe_name,
            description=f"Study material from {document_name}\n\n{summary[:200]}..."
        )
        
        # Export summary as text
        summary_filename = os.path.join(output_path, f"{safe_name}_{timestamp}_summary.txt")
        try:
            with open(summary_filename, 'w', encoding='utf-8') as f:
                f.write(f"Summary of {document_name}\n")
                f.write("=" * 50 + "\n\n")
                f.write(summary)
            
            summary_result = {"success": True, "path": summary_filename}
        except Exception as e:
            summary_result = {"success": False, "error": str(e)}
        
        return {
            "anki": anki_result,
            "summary": summary_result,
            "package_ready": anki_result["success"]
        }
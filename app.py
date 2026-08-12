from flask import Flask, render_template, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
import logging
from datetime import datetime
from pathlib import Path

from config import Config
from models import db, Document, Flashcard, QuizAttempt
from modules.pdf_parser import extract_text, get_pdf_info
from modules.ai import explain, generate_flashcards, generate_quiz_questions
from modules.quiz_generator import QuizGenerator, SpacedRepetition
from modules.anki_exporter import AnkiExporter
from modules.pdf_exporter import PDFExporter

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask app initialization
app = Flask(__name__)
app.config.from_object(Config)

# Database initialization
db.init_app(app)

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('exports', exist_ok=True)
os.makedirs('instance', exist_ok=True)

def allowed_file(filename):
    """Check if file is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ============================================================================
# ROUTES
# ============================================================================

@app.route("/", methods=["GET", "POST"])
def index():
    """Upload page"""
    if request.method == "POST":
        file = request.files.get("pdf")
        
        if not file:
            return render_template("index.html", error="Δεν επιλέχθηκε αρχείο"), 400
        
        if not allowed_file(file.filename):
            return render_template("index.html", error="Μόνο PDF αρχεία επιτρέπονται"), 400
        
        try:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            logger.info(f"Processing file: {filename}")
            
            # Extract text
            text = extract_text(filepath)
            
            # Generate summary
            summary = explain(text[:4000])
            
            # Generate flashcards
            flashcards = generate_flashcards(text[:4000])
            
            # Save to database
            doc = Document(
                filename=filename,
                original_filename=file.filename,
                file_path=filepath,
                text_content=text,
                summary=summary
            )
            
            # Add flashcards to document
            for fc in flashcards:
                flashcard = Flashcard(
                    question=fc['question'],
                    answer=fc['answer'],
                    difficulty=fc.get('difficulty', 'medium')
                )
                doc.flashcards.append(flashcard)
            
            db.session.add(doc)
            db.session.commit()
            
            logger.info(f"Document saved with ID: {doc.id}")
            
            return render_template(
                "document.html",
                doc_id=doc.id,
                filename=file.filename,
                summary=summary,
                text=text[:3000],
                flashcard_count=len(flashcards)
            )
        
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            return render_template("index.html", error=f"Σφάλμα: {str(e)}"), 500
    
    return render_template("index.html")

@app.route('/document/<int:doc_id>')
def document(doc_id):
    """View document details"""
    doc = Document.query.get_or_404(doc_id)
    return render_template(
        "document.html",
        doc_id=doc.id,
        filename=doc.original_filename,
        summary=doc.summary,
        text=doc.text_content[:3000],
        flashcard_count=len(doc.flashcards)
    )

@app.route('/flashcards/<int:doc_id>')
def flashcards(doc_id):
    """Flashcards page"""
    doc = Document.query.get_or_404(doc_id)
    
    cards = [
        {
            "id": fc.id,
            "question": fc.question,
            "answer": fc.answer,
            "difficulty": fc.difficulty
        }
        for fc in doc.flashcards
    ]
    
    return render_template(
        'flashcards.html',
        doc_id=doc.id,
        filename=doc.original_filename,
        cards=cards
    )

@app.route('/quiz/<int:doc_id>')
def quiz(doc_id):
    """Quiz page"""
    doc = Document.query.get_or_404(doc_id)
    
    # Generate quiz questions from document
    questions = generate_quiz_questions(doc.text_content[:5000], question_count=8)
    
    if not questions:
        return render_template(
            'quiz.html',
            doc_id=doc.id,
            filename=doc.original_filename,
            error="Αδυναμία δημιουργίας ερωτήσεων"
        )
    
    return render_template(
        'quiz.html',
        doc_id=doc.id,
        filename=doc.original_filename,
        questions=questions
    )

@app.route('/api/quiz/submit/<int:doc_id>', methods=['POST'])
def submit_quiz(doc_id):
    """Submit quiz answers"""
    doc = Document.query.get_or_404(doc_id)
    data = request.get_json()
    
    answers = data.get('answers', [])
    questions = data.get('questions', [])
    duration = data.get('duration_seconds', 0)
    
    # Calculate score
    result = QuizGenerator.calculate_score(answers, questions)
    
    if 'error' in result:
        return jsonify({"success": False, "error": result['error']}), 400
    
    # Save quiz attempt
    attempt = QuizAttempt(
        document_id=doc.id,
        score=result['score'],
        total_questions=result['total_questions'],
        correct_answers=result['correct_answers'],
        duration_seconds=duration
    )
    attempt.set_results(result['results'])
    
    db.session.add(attempt)
    db.session.commit()
    
    feedback = QuizGenerator.get_performance_feedback(result['score'])
    
    return jsonify({
        "success": True,
        "score": result['score'],
        "correct": result['correct_answers'],
        "total": result['total_questions'],
        "feedback": feedback,
        "results": result['results']
    })

# ============================================================================
# EXPORT ROUTES
# ============================================================================

@app.route('/export/anki/<int:doc_id>')
def export_anki(doc_id):
    """Export flashcards to Anki format"""
    doc = Document.query.get_or_404(doc_id)
    
    flashcards = [
        {
            "question": fc.question,
            "answer": fc.answer
        }
        for fc in doc.flashcards
    ]
    
    result = AnkiExporter.export_flashcards(
        flashcards,
        os.path.join('exports', f"{doc.id}_autostudy.apkg"),
        deck_name=doc.original_filename.rsplit('.', 1)[0],
        description=doc.summary[:200] if doc.summary else ""
    )
    
    if result['success']:
        return send_file(
            result['path'],
            as_attachment=True,
            download_name=result['filename']
        )
    else:
        return jsonify(result), 400

@app.route('/export/pdf/summary/<int:doc_id>')
def export_pdf_summary(doc_id):
    """Export summary as PDF"""
    doc = Document.query.get_or_404(doc_id)
    
    result = PDFExporter.export_summary(
        doc.original_filename,
        doc.summary if doc.summary else "No summary available",
        output_path='exports'
    )
    
    if result['success']:
        return send_file(
            result['path'],
            as_attachment=True,
            download_name=result['filename']
        )
    else:
        return jsonify(result), 400

@app.route('/export/pdf/flashcards/<int:doc_id>')
def export_pdf_flashcards(doc_id):
    """Export flashcards as PDF"""
    doc = Document.query.get_or_404(doc_id)
    
    flashcards = [
        {
            "question": fc.question,
            "answer": fc.answer
        }
        for fc in doc.flashcards
    ]
    
    result = PDFExporter.export_flashcards_pdf(
        doc.original_filename,
        flashcards,
        output_path='exports'
    )
    
    if result['success']:
        return send_file(
            result['path'],
            as_attachment=True,
            download_name=result['filename']
        )
    else:
        return jsonify(result), 400

# ============================================================================
# API ROUTES
# ============================================================================

@app.route('/api/documents')
def api_documents():
    """Get all documents"""
    docs = Document.query.order_by(Document.created_at.desc()).all()
    return jsonify([doc.to_dict() for doc in docs])

@app.route('/api/document/<int:doc_id>')
def api_document(doc_id):
    """Get document details"""
    doc = Document.query.get_or_404(doc_id)
    return jsonify({
        "id": doc.id,
        "filename": doc.original_filename,
        "created_at": doc.created_at.isoformat(),
        "summary": doc.summary,
        "flashcard_count": len(doc.flashcards),
        "quiz_attempts": len(doc.quiz_attempts)
    })

@app.route('/api/flashcard/<int:card_id>/review', methods=['POST'])
def review_flashcard(card_id):
    """Mark flashcard as reviewed"""
    card = Flashcard.query.get_or_404(card_id)
    data = request.get_json()
    
    is_correct = data.get('correct', False)
    
    card.review_count += 1
    if is_correct:
        card.correct_count += 1
    card.last_reviewed = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        "success": True,
        "card_id": card.id,
        "review_count": card.review_count,
        "correct_count": card.correct_count
    })

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    logger.error(f"Server error: {str(e)}")
    return render_template('500.html', error=str(e)), 500

@app.errorhandler(413)
def request_entity_too_large(e):
    return render_template('index.html', error="Το αρχείο είναι πολύ μεγάλο (max 50MB)"), 413

# ============================================================================
# CONTEXT PROCESSORS
# ============================================================================

@app.context_processor
def inject_config():
    return {
        'app_version': '1.0.0',
        'app_name': 'AutoStudy AI'
    }

# ============================================================================
# SHELL CONTEXT
# ============================================================================

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Document': Document,
        'Flashcard': Flashcard,
        'QuizAttempt': QuizAttempt
    }

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

with app.app_context():
    db.create_all()
    logger.info("Database initialized")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
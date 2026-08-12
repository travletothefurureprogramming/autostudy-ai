from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Document(db.Model):
    __tablename__ = "documents"
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    text_content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text, nullable=True)
    
    # Relationships
    flashcards = db.relationship("Flashcard", backref="document", cascade="all, delete-orphan")
    quiz_attempts = db.relationship("QuizAttempt", backref="document", cascade="all, delete-orphan")
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Document {self.original_filename}>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.original_filename,
            "created_at": self.created_at.isoformat(),
            "summary": self.summary[:200] + "..." if self.summary else None
        }

class Flashcard(db.Model):
    __tablename__ = "flashcards"
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"), nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    
    # Learning stats
    review_count = db.Column(db.Integer, default=0)
    correct_count = db.Column(db.Integer, default=0)
    difficulty = db.Column(db.String(20), default="medium")  # easy, medium, hard
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_reviewed = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Flashcard {self.question[:50]}>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "question": self.question,
            "answer": self.answer,
            "review_count": self.review_count,
            "correct_count": self.correct_count,
            "difficulty": self.difficulty
        }

class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"), nullable=False)
    
    score = db.Column(db.Float, nullable=False)  # percentage
    total_questions = db.Column(db.Integer, nullable=False)
    correct_answers = db.Column(db.Integer, nullable=False)
    
    # Detailed results (JSON)
    results = db.Column(db.Text, nullable=False)  # JSON array
    duration_seconds = db.Column(db.Integer, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<QuizAttempt Score: {self.score}%>"
    
    def get_results(self):
        return json.loads(self.results)
    
    def set_results(self, results):
        self.results = json.dumps(results)
    
    def to_dict(self):
        return {
            "id": self.id,
            "score": self.score,
            "total_questions": self.total_questions,
            "correct_answers": self.correct_answers,
            "created_at": self.created_at.isoformat(),
            "duration_seconds": self.duration_seconds
        }
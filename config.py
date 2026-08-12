import os
from datetime import timedelta

class Config:
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-key-change-in-production")
    DEBUG = os.getenv("FLASK_ENV") == "development"
    
    # Upload
    UPLOAD_FOLDER = "uploads"
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max
    ALLOWED_EXTENSIONS = {"pdf"}
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(os.path.dirname(__file__), 'instance', 'autostudy.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False  # Set True in production
    SESSION_COOKIE_HTTPONLY = True
    
    # AI Model
    AI_MODEL = os.getenv("AI_MODEL", "qwen2.5:3b")
    AI_TEMPERATURE = 0.2
    AI_MAX_TOKENS = 512
    
    # PDF Export
    PDF_PAGE_WIDTH = 210  # A4
    PDF_PAGE_HEIGHT = 297
    
    # Session timeout
    INACTIVITY_TIMEOUT = 3600  # 1 hour
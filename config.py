import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_ENV', 'development') == 'development'
    
    # API settings
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    WHISPER_MODEL = os.getenv('WHISPER_MODEL', 'base')
    
    # Upload settings
    UPLOAD_FOLDER = 'uploads'
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 100)) * 1024 * 1024
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'mp3,wav,m4a,mp4,webm').split(','))
    
    # Database settings
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'database/meetings.db')
    
    @staticmethod
    def init_app():
        """Initialize application directories"""
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        os.makedirs('static/css', exist_ok=True)
        os.makedirs('static/js', exist_ok=True)
        os.makedirs('templates', exist_ok=True)

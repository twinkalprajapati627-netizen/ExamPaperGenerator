import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-key-for-dev')
    
    # Database
    db_path = os.path.join(BASE_DIR, 'database', 'question_paper.db').replace('\\', '/')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Uploads & Exports Folder
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    EXPORT_PDF_FOLDER = os.path.join(BASE_DIR, 'exports', 'pdf')
    EXPORT_EXCEL_FOLDER = os.path.join(BASE_DIR, 'exports', 'excel')
    EXPORT_WORD_FOLDER = os.path.join(BASE_DIR, 'exports', 'word')
    LOG_FOLDER = os.path.join(BASE_DIR, 'logs')
    
    # Gemini API Key
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')

    @staticmethod
    def init_app(app):
        # Create necessary directories
        for folder in [Config.UPLOAD_FOLDER, Config.EXPORT_PDF_FOLDER, 
                       Config.EXPORT_EXCEL_FOLDER, Config.EXPORT_WORD_FOLDER, 
                       Config.LOG_FOLDER, os.path.join(BASE_DIR, 'database')]:
            os.makedirs(folder, exist_ok=True)

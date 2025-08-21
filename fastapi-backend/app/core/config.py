from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "DocuMind AI Backend"
    APP_NAME: str = "DocuMind FastAPI Backend"
    APP_VERSION: str = "1.0.0"
    
    # MongoDB
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb+srv://rohan45321dol:x0vmcW5scG5tsKSg@cluster0.sqdgwbj.mongodb.net/documind?retryWrites=true&w=majority")
    MONGODB_DB: str = os.getenv("MONGODB_DB", "documind")
    
    # Pinecone Vector Database
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "pcsk_5YLEBa_APJaEjdfECCqg1J6bCHtbqW5hC6R1ZYGVfm8HTsZrxZz9Q2VfxdMQCQA5K1fNR6")
    PINECONE_ENVIRONMENT: str = os.getenv("PINECONE_ENVIRONMENT", "gcp-starter")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "documind-vectors")
    
    # Google AI (Gemini)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "AIzaSyDkabrzQNUnOaI6MhaOS3Ni-qPqLxQxJp0")
    GEMINI_MODEL: str = "gemini-1.5-flash"
    
    # File Upload Settings
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_FILE_TYPES: list = ["pdf", "png", "jpg", "jpeg", "gif", "txt", "docx", "xlsx"]
    ALLOWED_EXTENSIONS: str = "pdf,png,jpg,jpeg,gif,txt,docx"
    UPLOAD_DIR: str = "uploads"
    
    # CORS Settings
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:3001"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # OCR Settings
    TESSERACT_CMD: str = "tesseract"
    OCR_LANGUAGES: list = ["eng", "spa", "fra", "deu"]  # English, Spanish, French, German
    
    # AI Processing
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    EMBEDDING_DIMENSION: int = 1536
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "documind-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 3600  # 1 hour
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

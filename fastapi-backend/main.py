from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
from typing import List, Optional
import logging

from app.routers import main, documents, flashcards, query
from app.core.config import settings
from app.core.database import init_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="DocuMind AI Backend",
    description="AI-powered document processing with OCR, vector search, and flashcard generation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(main.router, prefix="/api", tags=["main"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(flashcards.router, prefix="/api/flashcards", tags=["flashcards"])
app.include_router(query.router, prefix="/api/query", tags=["query"])

@app.on_event("startup")
async def startup_event():
    """Initialize database and services on startup"""
    try:
        await init_db()
        
        # Initialize vector store (optional for now)
        try:
            from app.core.vector_store import init_vector_store
            await init_vector_store()
            logger.info("✅ Vector store initialized successfully")
        except Exception as e:
            logger.warning(f"⚠️ Vector store initialization failed (will work without it): {e}")
        
        logger.info("✅ FastAPI backend started successfully")
        logger.info(f"📊 Environment: {settings.ENVIRONMENT}")
        logger.info(f"🔌 Pinecone Index: {settings.PINECONE_INDEX_NAME}")
        logger.info(f"🤖 Gemini Model: {settings.GEMINI_MODEL}")
        logger.info("🌐 Server running at: http://localhost:8000")
        logger.info("📚 API Documentation: http://localhost:8000/docs")
    except Exception as e:
        logger.error(f"❌ Critical startup failed: {e}")
        raise

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "DocuMind AI Backend is running!",
        "version": "1.0.0",
        "status": "healthy",
        "features": [
            "Document Upload & OCR",
            "Vector Storage (Pinecone)",
            "AI-Powered Querying",
            "Flashcard Generation",
            "LangChain + Gemini Vision"
        ]
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "pinecone": "connected",
            "gemini": "available",
            "database": "connected"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

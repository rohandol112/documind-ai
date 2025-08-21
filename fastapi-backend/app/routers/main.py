from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Document Processing API is running"
    }

@router.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Document Processing API",
        "version": "1.0.0",
        "description": "AI-powered document processing with OCR, vector search, and flashcard generation",
        "features": [
            "Document upload and OCR processing",
            "Vector-based semantic search",
            "AI-powered question answering",
            "Automated flashcard generation",
            "Learning progress tracking"
        ],
        "endpoints": {
            "documents": "/api/documents",
            "flashcards": "/api/flashcards", 
            "query": "/api/query",
            "health": "/api/health"
        }
    }

# FastAPI Backend Installation and Setup Guide

## Prerequisites

- Python 3.8+
- pip or conda package manager
- Environment variables set up

## Environment Variables

Create a `.env` file in the root directory with the following variables:

```env
# Database
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=documind_ai

# Pinecone Vector Store
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=documents
PINECONE_ENVIRONMENT=us-west1-gcp

# Google Gemini AI
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-1.5-flash

# File Upload
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=pdf,png,jpg,jpeg,txt,docx

# App Settings
ENVIRONMENT=development
SECRET_KEY=your_secret_key_here
```

## Installation

1. **Navigate to the backend directory:**
   ```bash
   cd document-processing-saas/fastapi-backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   
   **Windows:**
   ```bash
   venv\Scripts\activate
   ```
   
   **macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Install Tesseract OCR:**
   
   **Windows:**
   - Download and install from: https://github.com/UB-Mannheim/tesseract/wiki
   - Add Tesseract to your PATH environment variable
   
   **macOS:**
   ```bash
   brew install tesseract
   ```
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt update
   sudo apt install tesseract-ocr
   ```

## Running the Application

1. **Start the FastAPI server:**
   ```bash
   python main.py
   ```
   
   Or using uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Access the API:**
   - API Base URL: `http://localhost:8000`
   - Interactive API Documentation: `http://localhost:8000/docs`
   - Alternative Documentation: `http://localhost:8000/redoc`

## API Endpoints

### Main Routes
- `GET /` - API information and health check
- `GET /api/health` - Detailed health check

### Document Management
- `POST /api/documents/upload` - Upload and process documents
- `GET /api/documents/user/{user_id}` - Get user's documents
- `GET /api/documents/{document_id}` - Get specific document
- `DELETE /api/documents/{document_id}` - Delete document
- `GET /api/documents/{document_id}/analysis` - Get document analysis

### Flashcard Management
- `GET /api/flashcards/document/{document_id}` - Get document flashcards
- `GET /api/flashcards/user/{user_id}` - Get user's flashcards
- `GET /api/flashcards/{flashcard_id}` - Get specific flashcard
- `PUT /api/flashcards/{flashcard_id}/update` - Update flashcard progress
- `GET /api/flashcards/user/{user_id}/due` - Get due flashcards
- `DELETE /api/flashcards/{flashcard_id}` - Delete flashcard

### Query and Search
- `POST /api/query/semantic` - Semantic search across documents
- `POST /api/query/qa` - Question answering based on documents
- `POST /api/query/summary` - Generate document summaries
- `GET /api/query/stats/{user_id}` - Get user statistics
- `POST /api/query/regenerate-flashcards` - Regenerate flashcards

## Features

### Document Processing
- **OCR Text Extraction**: Supports PDF, images (PNG, JPG, JPEG), and text files
- **Vector Storage**: Documents are converted to embeddings and stored in Pinecone
- **AI Analysis**: Documents are analyzed using Google Gemini for insights and summaries

### Flashcard Generation
- **Automatic Generation**: AI-powered flashcard creation from document content
- **Learning Progress**: Track attempts, accuracy, and spaced repetition
- **Difficulty Levels**: Easy, medium, and hard categorization

### Search and Query
- **Semantic Search**: Vector-based similarity search across documents
- **Question Answering**: Context-aware Q&A using document content
- **Summarization**: Generate briefs, comprehensive summaries, or bullet points

### Integration
- **MongoDB**: Document and flashcard storage with indexing
- **Pinecone**: Vector database for semantic search
- **LangChain**: AI framework for document processing
- **Google Gemini**: Vision and language model for analysis

## Architecture

```
fastapi-backend/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables
└── app/
    ├── core/              # Core configuration and services
    │   ├── config.py      # Settings and environment variables
    │   ├── database.py    # MongoDB connection and setup
    │   └── vector_store.py # Pinecone vector database
    ├── services/          # Business logic services
    │   ├── ocr_service.py # OCR text extraction
    │   ├── ai_service.py  # AI analysis and generation
    │   └── document_service.py # Document processing pipeline
    └── routers/           # API route handlers
        ├── main.py        # Main routes and health checks
        ├── documents.py   # Document management endpoints
        ├── flashcards.py  # Flashcard management endpoints
        └── query.py       # Search and query endpoints
```

## Troubleshooting

### Common Issues

1. **Tesseract not found:**
   - Ensure Tesseract is installed and added to PATH
   - Windows users: Install from official GitHub releases

2. **Pinecone connection errors:**
   - Verify API key and environment in `.env` file
   - Check index name matches your Pinecone setup

3. **Gemini API errors:**
   - Ensure valid API key is set
   - Check API quota and usage limits

4. **MongoDB connection issues:**
   - Verify MongoDB is running locally or connection string is correct
   - Check database permissions

### Development

For development with auto-reload:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Deployment

For production deployment, consider:
- Using environment-specific configuration
- Setting up proper logging
- Implementing rate limiting
- Using HTTPS
- Configuring proper CORS origins

## Next Steps

1. Set up your environment variables
2. Install dependencies
3. Start the server
4. Test the endpoints using the interactive documentation
5. Integrate with your frontend application

The FastAPI backend provides a comprehensive document processing pipeline with AI-powered features for OCR, semantic search, and flashcard generation.

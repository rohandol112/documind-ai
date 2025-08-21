import os
import aiofiles
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
import hashlib
import mimetypes

from app.core.database import get_database
from app.core.config import settings

logger = logging.getLogger(__name__)

class SimpleDocumentProcessor:
    """Simplified document processor for local development without heavy AI processing"""
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(exist_ok=True)
    
    async def process_document(self, 
                             file_content: bytes, 
                             filename: str, 
                             user_id: str,
                             extract_flashcards: bool = True) -> Dict[str, Any]:
        """Process uploaded document - simplified for local development"""
        try:
            logger.info(f"🚀 Starting simplified document processing for {filename}")
            
            # Validate file
            file_info = await self._validate_file(file_content, filename)
            logger.info(f"✅ File validated: {file_info}")
            
            # Simple text extraction without heavy OCR processing
            if file_info["type"] == "text":
                # Simple text file - just decode
                text_content = file_content.decode('utf-8', errors='ignore')
            else:
                # For other files, use a placeholder for now
                text_content = f"Content extracted from {filename} ({file_info['type']} file, {file_info['size']} bytes)\n\nThis is a simplified version for local development. Full OCR processing will be implemented in production."
            
            # Generate document hash for deduplication
            doc_hash = self._generate_document_hash(text_content)
            logger.info(f"📄 Generated document hash: {doc_hash[:8]}...")
            
            # Check for duplicate
            db = await get_database()
            existing_doc = await db.documents.find_one({
                "user_id": user_id,
                "content_hash": doc_hash
            })
            
            if existing_doc:
                logger.info(f"📄 Document already exists: {existing_doc['_id']}")
                return {
                    "status": "success",
                    "document_id": str(existing_doc["_id"]),
                    "message": "Document already exists",
                    "duplicate": True
                }
            
            # Create simple document record
            document = {
                "user_id": user_id,
                "filename": filename,
                "content": text_content,
                "content_hash": doc_hash,
                "file_type": file_info["type"],
                "file_size": file_info["size"],
                "mime_type": file_info["mime_type"],
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "processed": True,
                "analysis": {
                    "summary": f"Document '{filename}' processed successfully",
                    "word_count": len(text_content.split()),
                    "character_count": len(text_content),
                    "estimated_reading_time": max(1, len(text_content.split()) // 200),
                    "language": "en"
                }
            }
            
            # Insert into database
            result = await db.documents.insert_one(document)
            document_id = str(result.inserted_id)
            logger.info(f"💾 Document saved to database: {document_id}")
            
            # Generate simple flashcards if requested
            flashcards_generated = 0
            if extract_flashcards and len(text_content) > 50:
                try:
                    # Create simple flashcards based on content
                    simple_flashcards = await self._create_simple_flashcards(
                        text_content, document_id, user_id
                    )
                    flashcards_generated = len(simple_flashcards)
                    logger.info(f"📚 Generated {flashcards_generated} simple flashcards")
                except Exception as e:
                    logger.warning(f"⚠️ Simple flashcard generation failed: {e}")
            
            return {
                "status": "success",
                "document_id": document_id,
                "message": "Document processed successfully",
                "filename": filename,
                "file_type": file_info["type"],
                "word_count": len(text_content.split()),
                "flashcards_generated": flashcards_generated,
                "duplicate": False
            }
            
        except Exception as e:
            logger.error(f"❌ Document processing failed: {e}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise Exception(f"Document processing failed: {str(e)}")
    
    async def _create_simple_flashcards(self, text: str, document_id: str, user_id: str) -> List[Dict[str, Any]]:
        """Create simple flashcards from text content"""
        try:
            db = await get_database()
            sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 20]
            
            flashcards = []
            for i, sentence in enumerate(sentences[:5]):  # Limit to 5 simple flashcards
                flashcard = {
                    "document_id": document_id,
                    "user_id": user_id,
                    "question": f"What does the document say about: {sentence[:50]}...?",
                    "answer": sentence,
                    "difficulty": "easy",
                    "category": "general",
                    "created_at": datetime.utcnow(),
                    "last_reviewed": None,
                    "next_review": datetime.utcnow(),
                    "review_count": 0,
                    "correct_count": 0,
                    "ease_factor": 2.5
                }
                
                result = await db.flashcards.insert_one(flashcard)
                flashcard["_id"] = str(result.inserted_id)
                flashcards.append(flashcard)
            
            return flashcards
            
        except Exception as e:
            logger.error(f"❌ Simple flashcard creation failed: {e}")
            return []
    
    async def _validate_file(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Validate uploaded file"""
        # Check file size
        if len(file_content) > settings.MAX_FILE_SIZE:
            raise Exception(f"File size exceeds maximum limit of {settings.MAX_FILE_SIZE} bytes")
        
        # Check file extension
        file_ext = Path(filename).suffix.lower().lstrip('.')
        if file_ext not in settings.ALLOWED_FILE_TYPES:
            raise Exception(f"File type '{file_ext}' not supported. Allowed types: {settings.ALLOWED_FILE_TYPES}")
        
        # Detect MIME type
        mime_type, _ = mimetypes.guess_type(filename)
        
        return {
            "extension": file_ext,
            "mime_type": mime_type,
            "size": len(file_content),
            "type": self._get_file_type(file_ext)
        }
    
    def _get_file_type(self, extension: str) -> str:
        """Determine file type category"""
        image_types = {"jpg", "jpeg", "png", "gif", "bmp", "tiff"}
        text_types = {"txt", "md", "csv"}
        doc_types = {"docx", "doc"}
        spreadsheet_types = {"xlsx", "xls"}
        
        if extension == "pdf":
            return "pdf"
        elif extension in image_types:
            return "image"
        elif extension in text_types:
            return "text"
        elif extension in doc_types:
            return "document"
        elif extension in spreadsheet_types:
            return "spreadsheet"
        else:
            return "other"
    
    def _generate_document_hash(self, text: str) -> str:
        """Generate hash for document deduplication"""
        return hashlib.md5(text.encode()).hexdigest()

# Global document processor instance
document_processor = SimpleDocumentProcessor()

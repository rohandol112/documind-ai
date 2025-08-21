import os
import aiofiles
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
import hashlib
import mimetypes
import json

from app.services.ocr_service import ocr_service
from app.services.ai_service import ai_service
from app.core.database import get_database
from app.core.config import settings

logger = logging.getLogger(__name__)

class EnhancedDocumentProcessor:
    """Enhanced document processor with LangChain + Gemini OCR and chat features"""
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(exist_ok=True)
        # Local vector storage (in-memory for now)
        self.local_vectors = {}
    
    async def process_document(self, 
                             file_content: bytes, 
                             filename: str, 
                             user_id: str,
                             extract_flashcards: bool = True) -> Dict[str, Any]:
        """Process uploaded document with LangChain + Gemini OCR"""
        try:
            logger.info(f"🚀 Starting enhanced document processing for {filename}")
            
            # Validate file
            file_info = await self._validate_file(file_content, filename)
            logger.info(f"✅ File validated: {file_info}")
            
            # Save file temporarily for OCR processing
            temp_file_path = await self._save_temp_file(file_content, filename)
            
            try:
                # Extract text using LangChain + Gemini OCR
                logger.info(f"🔍 Extracting text using LangChain + Gemini OCR...")
                ocr_result = await self._extract_text_with_gemini(temp_file_path, file_info["type"])
                
                if not ocr_result["text"].strip():
                    raise Exception("No text could be extracted from the document")
                
                logger.info(f"📄 Extracted {len(ocr_result['text'])} characters with confidence: {ocr_result.get('confidence', 'N/A')}")
                
                # Generate document hash for deduplication
                doc_hash = self._generate_document_hash(ocr_result["text"])
                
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
                
                # Create chunks for local vector storage
                chunks = await self._create_chunks(ocr_result["text"])
                
                # Store vectors locally for chat functionality
                await self._store_local_vectors(chunks, user_id, filename)
                
                # Generate AI analysis using LangChain + Gemini
                analysis = await self._analyze_document_with_ai(ocr_result["text"])
                
                # Create document record
                document = {
                    "user_id": user_id,
                    "filename": filename,
                    "content": ocr_result["text"],
                    "content_hash": doc_hash,
                    "file_type": file_info["type"],
                    "file_size": file_info["size"],
                    "mime_type": file_info["mime_type"],
                    "chunks": chunks,
                    "analysis": analysis,
                    "ocr_confidence": ocr_result.get("confidence", 0.0),
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                    "processed": True
                }
                
                # Insert into database
                result = await db.documents.insert_one(document)
                document_id = str(result.inserted_id)
                logger.info(f"💾 Document saved to database: {document_id}")
                
                # Generate flashcards using LangChain + Gemini if requested
                flashcards_generated = 0
                if extract_flashcards and len(ocr_result["text"]) > 100:
                    try:
                        flashcards = await ai_service.generate_flashcards(
                            ocr_result["text"], 
                            num_cards=min(8, max(3, len(ocr_result["text"]) // 300))
                        )
                        flashcards_generated = await self._store_flashcards(flashcards, document_id, user_id)
                        logger.info(f"📚 Generated {flashcards_generated} AI flashcards")
                    except Exception as e:
                        logger.warning(f"⚠️ AI flashcard generation failed: {e}")
                
                return {
                    "status": "success",
                    "document_id": document_id,
                    "message": "Document processed successfully with LangChain + Gemini",
                    "filename": filename,
                    "file_type": file_info["type"],
                    "word_count": len(ocr_result["text"].split()),
                    "flashcards_generated": flashcards_generated,
                    "chunks_created": len(chunks),
                    "analysis": analysis,
                    "duplicate": False
                }
                
            finally:
                # Clean up temporary file
                try:
                    if os.path.exists(temp_file_path):
                        os.unlink(temp_file_path)
                        logger.info(f"🗑️ Temporary file cleaned up: {temp_file_path}")
                except Exception as e:
                    logger.warning(f"⚠️ Failed to clean up temporary file: {e}")
            
        except Exception as e:
            logger.error(f"❌ Document processing failed: {e}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise Exception(f"Document processing failed: {str(e)}")
    
    async def chat_with_documents(self, query: str, user_id: str) -> Dict[str, Any]:
        """Chat with documents using LangChain + Gemini RAG"""
        try:
            logger.info(f"💬 Processing chat query: {query}")
            
            # Get relevant document chunks for the user
            relevant_chunks = await self._get_relevant_chunks(query, user_id)
            
            if not relevant_chunks:
                return {
                    "answer": "I don't have any documents to search through. Please upload some documents first!",
                    "sources": [],
                    "confidence": 0.0
                }
            
            # Use AI service for question answering with context
            answer = await ai_service.answer_question_with_context(query, relevant_chunks)
            
            return {
                "answer": answer.get("answer", "I couldn't generate an answer."),
                "sources": answer.get("sources", []),
                "confidence": answer.get("confidence", 0.0),
                "chunks_used": len(relevant_chunks)
            }
            
        except Exception as e:
            logger.error(f"❌ Chat query failed: {e}")
            return {
                "answer": f"Sorry, I encountered an error: {str(e)}",
                "sources": [],
                "confidence": 0.0
            }
    
    async def _extract_text_with_gemini(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Extract text using LangChain + Gemini OCR"""
        try:
            if file_type == "pdf":
                return await ocr_service.extract_text_from_pdf(file_path)
            elif file_type == "image":
                # Read image file for Gemini Vision
                async with aiofiles.open(file_path, 'rb') as f:
                    image_data = await f.read()
                return await ocr_service.extract_text_from_image(image_data)
            elif file_type == "text":
                # Direct text reading
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    text = await f.read()
                return {"text": text, "confidence": 1.0}
            elif file_type == "document":
                return await ocr_service.extract_text_from_document(file_path)
            else:
                raise Exception(f"Unsupported file type for OCR: {file_type}")
                
        except Exception as e:
            logger.error(f"❌ Gemini OCR extraction failed: {e}")
            raise
    
    async def _save_temp_file(self, file_content: bytes, filename: str) -> str:
        """Save file content to temporary file"""
        try:
            file_ext = Path(filename).suffix
            temp_file = tempfile.NamedTemporaryFile(
                delete=False, 
                suffix=file_ext,
                dir=self.upload_dir
            )
            
            async with aiofiles.open(temp_file.name, 'wb') as f:
                await f.write(file_content)
            
            logger.info(f"💾 Temporary file saved: {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            logger.error(f"❌ Failed to save temporary file: {e}")
            raise
    
    async def _create_chunks(self, text: str) -> List[str]:
        """Create text chunks for vector storage"""
        try:
            chunk_size = settings.CHUNK_SIZE
            chunk_overlap = settings.CHUNK_OVERLAP
            
            chunks = []
            start = 0
            text_length = len(text)
            
            while start < text_length:
                end = min(start + chunk_size, text_length)
                chunk = text[start:end]
                
                # Find sentence boundary if not at the end
                if end < text_length:
                    last_period = chunk.rfind('.')
                    last_newline = chunk.rfind('\n')
                    boundary = max(last_period, last_newline)
                    
                    if boundary > start + chunk_size // 2:
                        end = start + boundary + 1
                        chunk = text[start:end]
                
                chunks.append(chunk.strip())
                start = end - chunk_overlap
                
                if start >= text_length:
                    break
            
            logger.info(f"📄 Created {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"❌ Failed to create chunks: {e}")
            return [text]  # Fallback to single chunk
    
    async def _store_local_vectors(self, chunks: List[str], user_id: str, filename: str):
        """Store text chunks in local vector storage for chat"""
        try:
            # Simple local storage (in production, use proper vector DB)
            if user_id not in self.local_vectors:
                self.local_vectors[user_id] = []
            
            for i, chunk in enumerate(chunks):
                vector_entry = {
                    "text": chunk,
                    "filename": filename,
                    "chunk_index": i,
                    "timestamp": datetime.utcnow().isoformat()
                }
                self.local_vectors[user_id].append(vector_entry)
            
            logger.info(f"🔗 Stored {len(chunks)} chunks in local vector storage")
            
        except Exception as e:
            logger.error(f"❌ Failed to store local vectors: {e}")
    
    async def _get_relevant_chunks(self, query: str, user_id: str, top_k: int = 5) -> List[str]:
        """Get relevant document chunks for query (simple text matching for now)"""
        try:
            if user_id not in self.local_vectors:
                return []
            
            # Simple keyword matching (in production, use proper embedding similarity)
            query_words = set(query.lower().split())
            scored_chunks = []
            
            for chunk_data in self.local_vectors[user_id]:
                chunk_text = chunk_data["text"].lower()
                score = sum(1 for word in query_words if word in chunk_text)
                
                if score > 0:
                    scored_chunks.append((score, chunk_data["text"]))
            
            # Sort by relevance and return top_k
            scored_chunks.sort(key=lambda x: x[0], reverse=True)
            relevant_chunks = [chunk[1] for chunk in scored_chunks[:top_k]]
            
            logger.info(f"🔍 Found {len(relevant_chunks)} relevant chunks for query")
            return relevant_chunks
            
        except Exception as e:
            logger.error(f"❌ Failed to get relevant chunks: {e}")
            return []
    
    async def _analyze_document_with_ai(self, text: str) -> Dict[str, Any]:
        """Generate AI analysis using LangChain + Gemini"""
        try:
            # Get AI summary
            summary = await ai_service.generate_summary(text)
            
            return {
                "summary": summary,
                "word_count": len(text.split()),
                "character_count": len(text),
                "estimated_reading_time": max(1, len(text.split()) // 200),
                "language": "en",
                "generated_at": datetime.utcnow().isoformat(),
                "ai_powered": True
            }
            
        except Exception as e:
            logger.error(f"❌ AI analysis failed: {e}")
            return {
                "summary": "AI analysis not available",
                "word_count": len(text.split()),
                "character_count": len(text),
                "estimated_reading_time": max(1, len(text.split()) // 200),
                "language": "en",
                "generated_at": datetime.utcnow().isoformat(),
                "ai_powered": False,
                "error": str(e)
            }
    
    async def _store_flashcards(self, flashcards: List[Dict], document_id: str, user_id: str) -> int:
        """Store AI-generated flashcards in database"""
        try:
            db = await get_database()
            stored_count = 0
            
            for flashcard in flashcards:
                flashcard_doc = {
                    "document_id": document_id,
                    "user_id": user_id,
                    "question": flashcard.get("question", ""),
                    "answer": flashcard.get("answer", ""),
                    "difficulty": flashcard.get("difficulty", "medium"),
                    "category": flashcard.get("category", "general"),
                    "created_at": datetime.utcnow(),
                    "last_reviewed": None,
                    "next_review": datetime.utcnow(),
                    "review_count": 0,
                    "correct_count": 0,
                    "ease_factor": 2.5,
                    "ai_generated": True
                }
                
                await db.flashcards.insert_one(flashcard_doc)
                stored_count += 1
            
            return stored_count
            
        except Exception as e:
            logger.error(f"❌ Failed to store flashcards: {e}")
            return 0
    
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

# Global enhanced document processor instance
document_processor = EnhancedDocumentProcessor()

import os
import aiofiles
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
import hashlib
import mimetypes

from app.services.ocr_service import ocr_service
from app.services.ai_service import ai_service
from app.core.vector_store import vector_store
from app.core.database import get_database
from app.core.config import settings

logger = logging.getLogger(__name__)

class DocumentProcessor:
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
                })
                
                if existing_doc:
                    logger.info(f"📄 Document already exists: {existing_doc['_id']}")
                    return {
                        "document_id": str(existing_doc["_id"]),
                        "message": "Document already exists",
                        "duplicate": True
                    }
                
                # Create chunks for vector storage
                chunks = await self._create_chunks(ocr_result["text"])
                
                # Store in vector database
                vector_ids = await self._store_vectors(chunks, user_id, filename)
                
                # Generate AI analysis
                analysis = await self._analyze_document(ocr_result["text"])
                
                # Generate flashcards if requested
                flashcards = []
                if extract_flashcards and len(ocr_result["text"]) > 100:
                    try:
                        flashcards = await ai_service.generate_flashcards(
                            ocr_result["text"], 
                            num_cards=min(10, max(3, len(ocr_result["text"]) // 500))
                        )
                    except Exception as e:
                        logger.warning(f"⚠️ Flashcard generation failed: {e}")
                
                # Save document to database
                document_data = {
                    "user_id": user_id,
                    "filename": filename,
                    "original_filename": filename,
                    "file_type": file_info["type"],
                    "file_size": len(file_content),
                    "content": ocr_result["text"],
                    "content_hash": doc_hash,
                    "ocr_confidence": ocr_result.get("confidence", 0),
                    "language": ocr_result.get("language", "eng"),
                    "vector_ids": vector_ids,
                    "analysis": analysis,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                    "status": "processed"
                }
                
                result = await db.documents.insert_one(document_data)
                document_id = str(result.inserted_id)
                
                # Save flashcards if generated
                if flashcards:
                    await self._save_flashcards(flashcards, document_id, user_id)
                
                logger.info(f"✅ Document processed successfully: {document_id}")
                
                return {
                    "document_id": document_id,
                    "filename": filename,
                    "content_length": len(ocr_result["text"]),
                    "ocr_confidence": ocr_result.get("confidence", 0),
                    "language": ocr_result.get("language", "eng"),
                    "chunks_created": len(chunks),
                    "vector_ids": vector_ids,
                    "analysis": analysis,
                    "flashcards_count": len(flashcards),
                    "status": "success"
                }
                
            finally:
                # Clean up temp file
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                    
        except Exception as e:
            logger.error(f"❌ Document processing failed: {e}")
            raise Exception(f"Document processing failed: {str(e)}")
    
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
    
    async def _save_temp_file(self, file_content: bytes, filename: str) -> str:
        """Save file content to temporary file and return path"""
        try:
            # Create temporary file with original extension
            file_ext = Path(filename).suffix
            temp_file = tempfile.NamedTemporaryFile(
                delete=False, 
                suffix=file_ext,
                dir=self.upload_dir
            )
            
            # Write content to temporary file
            async with aiofiles.open(temp_file.name, 'wb') as f:
                await f.write(file_content)
            
            logger.info(f"💾 Temporary file saved: {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            logger.error(f"❌ Failed to save temporary file: {e}")
            raise Exception(f"Failed to save temporary file: {str(e)}")
    
    async def _extract_text(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Extract text from file using appropriate method"""
        try:
            logger.info(f"🔍 Extracting text from {file_type} file: {file_path}")
            
            if file_type == "pdf":
                return await ocr_service.extract_text_from_pdf(file_path)
            elif file_type == "image":
                # Read image file
                async with aiofiles.open(file_path, 'rb') as f:
                    image_data = await f.read()
                return await ocr_service.extract_text_from_image(image_data)
            elif file_type == "text":
                # Read text file directly
                async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                    text = await f.read()
                return {"text": text, "confidence": 1.0}
            elif file_type == "document":
                # Use OCR service for document files
                return await ocr_service.extract_text_from_document(file_path)
            else:
                raise Exception(f"Unsupported file type for text extraction: {file_type}")
                
        except Exception as e:
            logger.error(f"❌ Text extraction failed: {e}")
            raise Exception(f"Text extraction failed: {str(e)}")
        finally:
            # Clean up temporary file
            try:
                if os.path.exists(file_path):
                    os.unlink(file_path)
                    logger.info(f"🗑️ Temporary file cleaned up: {file_path}")
            except Exception as e:
                logger.warning(f"⚠️ Failed to clean up temporary file {file_path}: {e}")
    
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
    
    async def _create_chunks(self, text: str) -> List[str]:
        """Split text into chunks for vector storage"""
        try:
            # Simple chunking strategy
            chunk_size = settings.CHUNK_SIZE
            chunk_overlap = settings.CHUNK_OVERLAP
            
            chunks = []
            start = 0
            text_length = len(text)
            
            while start < text_length:
                end = min(start + chunk_size, text_length)
                chunk = text[start:end]
                
                # Find the last sentence boundary if not at the end
                if end < text_length:
                    last_period = chunk.rfind('.')
                    last_newline = chunk.rfind('\n')
                    boundary = max(last_period, last_newline)
                    
                    if boundary > start + chunk_size // 2:  # Only if boundary is reasonable
                        end = start + boundary + 1
                        chunk = text[start:end]
                
                chunks.append(chunk.strip())
                start = end - chunk_overlap
                
                if start >= text_length:
                    break
            
            logger.info(f"📄 Created {len(chunks)} chunks from document")
            return chunks
            
        except Exception as e:
            logger.error(f"❌ Failed to create chunks: {e}")
            raise Exception(f"Failed to create chunks: {str(e)}")
    
    async def _store_vectors(self, chunks: List[str], user_id: str, filename: str) -> List[str]:
        """Store text chunks in vector database"""
        try:
            if not vector_store.available:
                logger.warning("⚠️ Vector store not available - skipping vector storage")
                return []
            
            # Create metadata for each chunk
            metadatas = []
            for i, chunk in enumerate(chunks):
                metadata = {
                    "user_id": user_id,
                    "filename": filename,
                    "chunk_index": i,
                    "chunk_count": len(chunks),
                    "timestamp": datetime.utcnow().isoformat()
                }
                metadatas.append(metadata)
            
            # Store in vector database
            vector_ids = await vector_store.add_documents(
                texts=chunks,
                metadatas=metadatas
            )
            
            logger.info(f"🔗 Stored {len(vector_ids)} vectors in database")
            return vector_ids
            
        except Exception as e:
            logger.error(f"❌ Failed to store vectors: {e}")
            # Don't fail the entire process if vector storage fails
            logger.warning("⚠️ Continuing without vector storage")
            return []
    
    async def _analyze_document(self, text: str) -> Dict[str, Any]:
        """Generate AI analysis of document"""
        try:
            # Get summary from AI service
            summary = await ai_service.generate_summary(text)
            
            # Basic analysis
            analysis = {
                "summary": summary,
                "word_count": len(text.split()),
                "character_count": len(text),
                "estimated_reading_time": len(text.split()) // 200,  # Assume 200 WPM
                "language": "en",  # Default to English for now
                "generated_at": datetime.utcnow().isoformat()
            }
            
            logger.info("🧠 Document analysis completed")
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Document analysis failed: {e}")
            # Return basic analysis if AI fails
            return {
                "summary": "Analysis not available",
                "word_count": len(text.split()),
                "character_count": len(text),
                "estimated_reading_time": len(text.split()) // 200,
                "language": "en",
                "generated_at": datetime.utcnow().isoformat(),
                "error": str(e)
            }

# Global document processor instance
document_processor = DocumentProcessor()

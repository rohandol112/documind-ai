from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from typing import List, Optional
import logging

from app.services.document_service_enhanced import document_processor
from app.core.database import get_database

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    extract_flashcards: bool = Form(True)
):
    """Upload and process a document"""
    try:
        logger.info(f"📁 Received upload request: filename={file.filename}, user_id={user_id}")
        
        # Validate file upload
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Read file content
        file_content = await file.read()
        logger.info(f"📄 File read successfully: {len(file_content)} bytes")
        
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="Empty file provided")
        
        # Process document
        logger.info("🔄 Starting document processing...")
        result = await document_processor.process_document(
            file_content=file_content,
            filename=file.filename,
            user_id=user_id,
            extract_flashcards=extract_flashcards
        )
        logger.info(f"✅ Document processing completed: {result}")
        
        return JSONResponse(
            status_code=201 if result.get("status") == "success" else 200,
            content={
                "message": "Document processed successfully" if result.get("status") == "success" else result.get("message"),
                "data": result
            }
        )
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"❌ Document upload failed: {e}")
        logger.error(f"❌ Full traceback: {error_details}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/user/{user_id}")
async def get_user_documents(user_id: str, skip: int = 0, limit: int = 20):
    """Get all documents for a user"""
    try:
        db = await get_database()
        
        # Get documents with pagination
        cursor = db.documents.find(
            {"user_id": user_id},
            {"content": 0, "vector_ids": 0}  # Exclude large fields
        ).sort("created_at", -1).skip(skip).limit(limit)
        
        documents = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            documents.append(doc)
        
        # Get total count
        total = await db.documents.count_documents({"user_id": user_id})
        
        return {
            "documents": documents,
            "total": total,
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get user documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}")
async def get_document(document_id: str, user_id: str):
    """Get a specific document"""
    try:
        db = await get_database()
        
        document = await db.documents.find_one({
            "_id": document_id,
            "user_id": user_id
        })
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        document["_id"] = str(document["_id"])
        return document
        
    except Exception as e:
        logger.error(f"❌ Failed to get document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{document_id}")
async def delete_document(document_id: str, user_id: str):
    """Delete a document and its associated data"""
    try:
        db = await get_database()
        
        # Get document to retrieve vector IDs
        document = await db.documents.find_one({
            "_id": document_id,
            "user_id": user_id
        })
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete from vector store
        if "vector_ids" in document and document["vector_ids"]:
            try:
                from app.core.vector_store import vector_store
                await vector_store.delete_documents(document["vector_ids"])
            except Exception as e:
                logger.warning(f"⚠️ Failed to delete vectors: {e}")
        
        # Delete flashcards
        await db.flashcards.delete_many({"document_id": document_id})
        
        # Delete document
        result = await db.documents.delete_one({
            "_id": document_id,
            "user_id": user_id
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {"message": "Document deleted successfully"}
        
    except Exception as e:
        logger.error(f"❌ Failed to delete document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}/analysis")
async def get_document_analysis(document_id: str, user_id: str):
    """Get AI analysis of a document"""
    try:
        db = await get_database()
        
        document = await db.documents.find_one({
            "_id": document_id,
            "user_id": user_id
        }, {"analysis": 1, "filename": 1})
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "document_id": document_id,
            "filename": document.get("filename"),
            "analysis": document.get("analysis", {})
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get document analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat_with_documents(
    query: str = Form(...),
    user_id: str = Form(...)
):
    """Chat with uploaded documents using LangChain + Gemini RAG"""
    try:
        logger.info(f"💬 Processing chat query from user: {user_id}")
        
        # Use the enhanced document processor's chat functionality
        result = await document_processor.chat_with_documents(query, user_id)
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "Chat response generated successfully",
                "data": {
                    "query": query,
                    "answer": result["answer"],
                    "sources": result["sources"],
                    "confidence": result["confidence"],
                    "chunks_used": result.get("chunks_used", 0)
                }
            }
        )
        
    except Exception as e:
        logger.error(f"❌ Chat query failed: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

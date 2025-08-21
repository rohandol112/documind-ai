from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import logging

from app.core.vector_store import vector_store
from app.core.database import get_database
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/semantic")
async def semantic_search(
    query: str,
    user_id: str,
    document_id: Optional[str] = None,
    top_k: int = Query(5, ge=1, le=20)
):
    """Perform semantic search across user's documents"""
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Build metadata filter
        metadata_filter = {"user_id": user_id}
        if document_id:
            metadata_filter["document_id"] = document_id
        
        # Perform semantic search
        results = await vector_store.similarity_search(
            query=query,
            top_k=top_k,
            metadata_filter=metadata_filter
        )
        
        # Format results
        formatted_results = []
        for result in results:
            formatted_results.append({
                "content": result.page_content,
                "metadata": result.metadata,
                "score": getattr(result, 'score', None)
            })
        
        return {
            "query": query,
            "results": formatted_results,
            "total_results": len(formatted_results)
        }
        
    except Exception as e:
        logger.error(f"❌ Semantic search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/qa")
async def question_answering(
    question: str,
    user_id: str,
    document_id: Optional[str] = None,
    context_chunks: int = Query(3, ge=1, le=10)
):
    """Answer questions based on user's documents"""
    try:
        if not question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Get relevant context using semantic search
        metadata_filter = {"user_id": user_id}
        if document_id:
            metadata_filter["document_id"] = document_id
        
        context_results = await vector_store.similarity_search(
            query=question,
            top_k=context_chunks,
            metadata_filter=metadata_filter
        )
        
        if not context_results:
            return {
                "question": question,
                "answer": "I couldn't find relevant information in your documents to answer this question.",
                "sources": []
            }
        
        # Prepare context for AI
        context = "\n\n".join([result.page_content for result in context_results])
        
        # Generate answer using AI service
        answer = await ai_service.answer_question(
            question=question,
            context=context
        )
        
        # Format sources
        sources = []
        for result in context_results:
            sources.append({
                "document_id": result.metadata.get("document_id"),
                "filename": result.metadata.get("filename"),
                "page": result.metadata.get("page", 1),
                "chunk_id": result.metadata.get("chunk_id")
            })
        
        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "context_used": len(context_results)
        }
        
    except Exception as e:
        logger.error(f"❌ Question answering failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summary")
async def generate_summary(
    user_id: str,
    document_id: Optional[str] = None,
    summary_type: str = Query("comprehensive", regex="^(brief|comprehensive|bullet_points)$")
):
    """Generate summary of documents"""
    try:
        db = await get_database()
        
        # Build query
        query = {"user_id": user_id}
        if document_id:
            query["_id"] = document_id
        
        # Get document(s) content
        documents = []
        async for doc in db.documents.find(query, {"content": 1, "filename": 1, "_id": 1}):
            documents.append({
                "id": str(doc["_id"]),
                "filename": doc.get("filename", "Unknown"),
                "content": doc.get("content", "")
            })
        
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found")
        
        # Combine content for summary
        if len(documents) == 1:
            content = documents[0]["content"]
            context = f"Document: {documents[0]['filename']}\n\n{content}"
        else:
            content_parts = []
            for doc in documents:
                content_parts.append(f"=== {doc['filename']} ===\n{doc['content']}")
            context = "\n\n".join(content_parts)
        
        # Generate summary using AI service
        summary = await ai_service.generate_summary(
            text=context,
            summary_type=summary_type
        )
        
        return {
            "summary": summary,
            "summary_type": summary_type,
            "documents_summarized": len(documents),
            "document_info": [
                {"id": doc["id"], "filename": doc["filename"]} 
                for doc in documents
            ]
        }
        
    except Exception as e:
        logger.error(f"❌ Summary generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats/{user_id}")
async def get_user_stats(user_id: str):
    """Get user's document and learning statistics"""
    try:
        db = await get_database()
        
        # Get document stats
        total_documents = await db.documents.count_documents({"user_id": user_id})
        
        # Get flashcard stats
        total_flashcards = await db.flashcards.count_documents({"user_id": user_id})
        
        # Get flashcard accuracy
        flashcard_stats = await db.flashcards.aggregate([
            {"$match": {"user_id": user_id, "total_attempts": {"$gt": 0}}},
            {"$group": {
                "_id": None,
                "avg_accuracy": {"$avg": "$accuracy"},
                "total_attempts": {"$sum": "$total_attempts"},
                "total_correct": {"$sum": "$correct_attempts"}
            }}
        ]).to_list(length=1)
        
        accuracy_data = flashcard_stats[0] if flashcard_stats else {
            "avg_accuracy": 0,
            "total_attempts": 0,
            "total_correct": 0
        }
        
        # Get recent activity (last 30 days would require date filtering)
        recent_documents = await db.documents.count_documents({
            "user_id": user_id
            # Add date filter for last 30 days if needed
        })
        
        return {
            "user_id": user_id,
            "documents": {
                "total": total_documents,
                "recent": recent_documents
            },
            "flashcards": {
                "total": total_flashcards,
                "average_accuracy": round(accuracy_data["avg_accuracy"], 2) if accuracy_data["avg_accuracy"] else 0,
                "total_attempts": accuracy_data["total_attempts"],
                "total_correct": accuracy_data["total_correct"]
            },
            "learning_progress": {
                "overall_accuracy": round(
                    (accuracy_data["total_correct"] / accuracy_data["total_attempts"]) * 100, 1
                ) if accuracy_data["total_attempts"] > 0 else 0
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get user stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/regenerate-flashcards")
async def regenerate_flashcards(
    document_id: str,
    user_id: str,
    num_flashcards: int = Query(10, ge=1, le=50)
):
    """Regenerate flashcards for a specific document"""
    try:
        db = await get_database()
        
        # Get document
        document = await db.documents.find_one({
            "_id": document_id,
            "user_id": user_id
        })
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete existing flashcards
        await db.flashcards.delete_many({
            "document_id": document_id,
            "user_id": user_id
        })
        
        # Generate new flashcards
        content = document.get("content", "")
        if not content:
            raise HTTPException(status_code=400, detail="Document has no content to generate flashcards from")
        
        flashcards_data = await ai_service.generate_flashcards(
            text=content,
            num_flashcards=num_flashcards
        )
        
        # Save new flashcards
        new_flashcards = []
        for i, flashcard in enumerate(flashcards_data):
            flashcard_doc = {
                "_id": f"{document_id}_flashcard_{i}",
                "document_id": document_id,
                "user_id": user_id,
                "question": flashcard["question"],
                "answer": flashcard["answer"],
                "difficulty": flashcard.get("difficulty", "medium"),
                "category": flashcard.get("category", "general"),
                "total_attempts": 0,
                "correct_attempts": 0,
                "correct_streak": 0,
                "accuracy": 0.0,
                "next_review_days": 1,
                "created_at": "$$NOW"
            }
            new_flashcards.append(flashcard_doc)
        
        if new_flashcards:
            result = await db.flashcards.insert_many(new_flashcards)
            inserted_count = len(result.inserted_ids)
        else:
            inserted_count = 0
        
        return {
            "message": f"Generated {inserted_count} new flashcards",
            "document_id": document_id,
            "flashcards_generated": inserted_count
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to regenerate flashcards: {e}")
        raise HTTPException(status_code=500, detail=str(e))

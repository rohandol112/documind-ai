from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import logging

from app.core.database import get_database

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/document/{document_id}")
async def get_document_flashcards(
    document_id: str,
    user_id: str,
    skip: int = 0,
    limit: int = 50
):
    """Get all flashcards for a specific document"""
    try:
        db = await get_database()
        
        # Verify document exists and belongs to user
        document = await db.documents.find_one({
            "_id": document_id,
            "user_id": user_id
        }, {"_id": 1})
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get flashcards with pagination
        cursor = db.flashcards.find(
            {"document_id": document_id, "user_id": user_id}
        ).sort("created_at", -1).skip(skip).limit(limit)
        
        flashcards = []
        async for flashcard in cursor:
            flashcard["_id"] = str(flashcard["_id"])
            flashcards.append(flashcard)
        
        # Get total count
        total = await db.flashcards.count_documents({
            "document_id": document_id,
            "user_id": user_id
        })
        
        return {
            "flashcards": flashcards,
            "total": total,
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get document flashcards: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/{user_id}")
async def get_user_flashcards(
    user_id: str,
    document_id: Optional[str] = None,
    difficulty: Optional[str] = Query(None, regex="^(easy|medium|hard)$"),
    skip: int = 0,
    limit: int = 50
):
    """Get all flashcards for a user with optional filtering"""
    try:
        db = await get_database()
        
        # Build filter query
        filter_query = {"user_id": user_id}
        if document_id:
            filter_query["document_id"] = document_id
        if difficulty:
            filter_query["difficulty"] = difficulty
        
        # Get flashcards with pagination
        cursor = db.flashcards.find(filter_query).sort("created_at", -1).skip(skip).limit(limit)
        
        flashcards = []
        async for flashcard in cursor:
            flashcard["_id"] = str(flashcard["_id"])
            flashcards.append(flashcard)
        
        # Get total count
        total = await db.flashcards.count_documents(filter_query)
        
        return {
            "flashcards": flashcards,
            "total": total,
            "skip": skip,
            "limit": limit,
            "filters": {
                "document_id": document_id,
                "difficulty": difficulty
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get user flashcards: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{flashcard_id}")
async def get_flashcard(flashcard_id: str, user_id: str):
    """Get a specific flashcard"""
    try:
        db = await get_database()
        
        flashcard = await db.flashcards.find_one({
            "_id": flashcard_id,
            "user_id": user_id
        })
        
        if not flashcard:
            raise HTTPException(status_code=404, detail="Flashcard not found")
        
        flashcard["_id"] = str(flashcard["_id"])
        return flashcard
        
    except Exception as e:
        logger.error(f"❌ Failed to get flashcard: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{flashcard_id}/update")
async def update_flashcard_progress(
    flashcard_id: str,
    user_id: str,
    correct: bool,
    time_taken: Optional[float] = None
):
    """Update flashcard learning progress"""
    try:
        db = await get_database()
        
        # Get current flashcard
        flashcard = await db.flashcards.find_one({
            "_id": flashcard_id,
            "user_id": user_id
        })
        
        if not flashcard:
            raise HTTPException(status_code=404, detail="Flashcard not found")
        
        # Update progress metrics
        current_streak = flashcard.get("correct_streak", 0)
        total_attempts = flashcard.get("total_attempts", 0)
        correct_attempts = flashcard.get("correct_attempts", 0)
        
        # Calculate new values
        new_total_attempts = total_attempts + 1
        new_correct_attempts = correct_attempts + (1 if correct else 0)
        new_streak = (current_streak + 1) if correct else 0
        
        # Simple spaced repetition algorithm
        if correct:
            if new_streak <= 1:
                next_review = 1  # 1 day
            elif new_streak <= 3:
                next_review = 3  # 3 days
            elif new_streak <= 5:
                next_review = 7  # 1 week
            else:
                next_review = 14  # 2 weeks
        else:
            next_review = 1  # Review again tomorrow
        
        # Update document
        update_data = {
            "total_attempts": new_total_attempts,
            "correct_attempts": new_correct_attempts,
            "correct_streak": new_streak,
            "accuracy": new_correct_attempts / new_total_attempts,
            "next_review_days": next_review,
            "last_reviewed": "$$NOW"
        }
        
        if time_taken is not None:
            # Update average time
            current_avg_time = flashcard.get("average_time", 0)
            current_attempts = total_attempts
            if current_attempts > 0:
                new_avg_time = ((current_avg_time * current_attempts) + time_taken) / new_total_attempts
            else:
                new_avg_time = time_taken
            update_data["average_time"] = new_avg_time
        
        result = await db.flashcards.update_one(
            {"_id": flashcard_id, "user_id": user_id},
            {"$set": update_data, "$currentDate": {"last_reviewed": True}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Flashcard not found")
        
        return {
            "message": "Progress updated successfully",
            "correct": correct,
            "new_streak": new_streak,
            "accuracy": new_correct_attempts / new_total_attempts,
            "next_review_days": next_review
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to update flashcard progress: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/{user_id}/due")
async def get_due_flashcards(user_id: str, limit: int = 20):
    """Get flashcards that are due for review"""
    try:
        db = await get_database()
        
        # Get flashcards due for review (simplified - just get recently created ones)
        cursor = db.flashcards.find({
            "user_id": user_id,
            "$or": [
                {"last_reviewed": {"$exists": False}},
                {"next_review_days": {"$lte": 1}}  # Simplified due date logic
            ]
        }).limit(limit)
        
        flashcards = []
        async for flashcard in cursor:
            flashcard["_id"] = str(flashcard["_id"])
            flashcards.append(flashcard)
        
        return {
            "flashcards": flashcards,
            "count": len(flashcards)
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get due flashcards: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{flashcard_id}")
async def delete_flashcard(flashcard_id: str, user_id: str):
    """Delete a specific flashcard"""
    try:
        db = await get_database()
        
        result = await db.flashcards.delete_one({
            "_id": flashcard_id,
            "user_id": user_id
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Flashcard not found")
        
        return {"message": "Flashcard deleted successfully"}
        
    except Exception as e:
        logger.error(f"❌ Failed to delete flashcard: {e}")
        raise HTTPException(status_code=500, detail=str(e))

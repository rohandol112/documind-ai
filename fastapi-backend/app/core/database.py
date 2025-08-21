from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ServerSelectionTimeoutError
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class Database:
    client: AsyncIOMotorClient = None
    database = None

db = Database()

async def get_database():
    """Get database instance"""
    return db.database

async def connect_to_mongo():
    """Create database connection"""
    try:
        db.client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000
        )
        # Test the connection
        await db.client.admin.command('ping')
        db.database = db.client[settings.MONGODB_DB]
        logger.info("✅ Connected to MongoDB successfully")
    except ServerSelectionTimeoutError as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        raise Exception("Could not connect to MongoDB")

async def close_mongo_connection():
    """Close database connection"""
    if db.client:
        db.client.close()
        logger.info("🔌 Disconnected from MongoDB")

async def init_db():
    """Initialize database and create indexes"""
    await connect_to_mongo()
    
    # Create indexes for documents collection
    try:
        documents_collection = db.database.documents
        
        # Index for user_id and document searches
        await documents_collection.create_index("user_id")
        await documents_collection.create_index("filename")
        await documents_collection.create_index("created_at")
        await documents_collection.create_index([("user_id", 1), ("created_at", -1)])
        
        # Text index for content search
        await documents_collection.create_index([("content", "text"), ("title", "text")])
        
        # Flashcards collection indexes
        flashcards_collection = db.database.flashcards
        await flashcards_collection.create_index("user_id")
        await flashcards_collection.create_index("document_id")
        await flashcards_collection.create_index([("user_id", 1), ("document_id", 1)])
        
        logger.info("📚 Database indexes created successfully")
    except Exception as e:
        logger.error(f"❌ Error creating indexes: {e}")
        raise

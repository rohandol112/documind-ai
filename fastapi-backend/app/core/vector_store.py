try:
    from pinecone import Pinecone, ServerlessSpec
    from langchain_pinecone import PineconeVectorStore
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False

from langchain_google_genai import GoogleGenerativeAIEmbeddings
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self):
        self.pc = None
        self.index = None
        self.embeddings = None
        self.vector_store = None
        self.available = PINECONE_AVAILABLE
    
    async def initialize(self):
        """Initialize Pinecone and embedding model"""
        if not PINECONE_AVAILABLE:
            logger.warning("⚠️ Pinecone not available - vector search will be disabled")
            return False
            
        try:
            # Initialize Pinecone
            self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
            
            # Initialize embeddings model
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=settings.GEMINI_API_KEY
            )
            
            # Check if index exists, create if not
            if settings.PINECONE_INDEX_NAME not in self.pc.list_indexes().names():
                logger.info(f"Creating Pinecone index: {settings.PINECONE_INDEX_NAME}")
                self.pc.create_index(
                    name=settings.PINECONE_INDEX_NAME,
                    dimension=768,  # Gemini embedding dimension
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"  # Free plan supported region
                    )
                )
            
            # Get index
            self.index = self.pc.Index(settings.PINECONE_INDEX_NAME)
            
            # Initialize vector store
            self.vector_store = PineconeVectorStore(
                index=self.index,
                embedding=self.embeddings,
                text_key="text"
            )
            
            logger.info("✅ Vector store initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize vector store: {e}")
            return False
    
    async def add_documents(self, texts: list, metadatas: list = None, ids: list = None):
        """Add documents to vector store"""
        if not self.available or not self.vector_store:
            logger.warning("⚠️ Vector store not available - skipping document indexing")
            return []
            
        try:
            return await self.vector_store.aadd_texts(
                texts=texts,
                metadatas=metadatas or [],
                ids=ids
            )
        except Exception as e:
            logger.error(f"❌ Error adding documents: {e}")
            raise
    
    async def similarity_search(self, query: str, k: int = 4, filter: dict = None):
        """Search for similar documents"""
        if not self.available or not self.vector_store:
            logger.warning("⚠️ Vector store not available - returning empty results")
            return []
            
        try:
            return await self.vector_store.asimilarity_search(
                query=query,
                k=k,
                filter=filter
            )
        except Exception as e:
            logger.error(f"❌ Error in similarity search: {e}")
            raise
    
    async def similarity_search_with_score(self, query: str, k: int = 4, filter: dict = None):
        """Search for similar documents with scores"""
        if not self.available or not self.vector_store:
            logger.warning("⚠️ Vector store not available - returning empty results")
            return []
            
        try:
            return await self.vector_store.asimilarity_search_with_score(
                query=query,
                k=k,
                filter=filter
            )
        except Exception as e:
            logger.error(f"❌ Error in similarity search with score: {e}")
            raise
    
    async def delete_documents(self, ids: list):
        """Delete documents from vector store"""
        try:
            self.index.delete(ids=ids)
            logger.info(f"🗑️ Deleted {len(ids)} documents from vector store")
        except Exception as e:
            logger.error(f"❌ Error deleting documents: {e}")
            raise

# Global vector store instance
vector_store = VectorStore()

async def init_vector_store():
    """Initialize the global vector store instance"""
    await vector_store.initialize()

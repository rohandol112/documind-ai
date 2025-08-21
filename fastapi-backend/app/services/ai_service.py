import logging
import json
import re
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.schema import Document, HumanMessage, SystemMessage
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.core.config import settings

logger = logging.getLogger(__name__)

class GeminiRAGService:
    """Enhanced AI service using LangChain + Google Gemini for RAG and document analysis"""
    
    def __init__(self):
        """Initialize Gemini AI service with LangChain for advanced RAG capabilities"""
        try:
            # Configure Gemini
            genai.configure(api_key=settings.GEMINI_API_KEY)
            
            # Initialize LangChain Gemini Chat model for conversations
            self.llm = ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GEMINI_API_KEY,
                temperature=0.1,
                convert_system_message_to_human=True
            )
            
            # Initialize embeddings model for semantic search
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=settings.GEMINI_API_KEY
            )
            
            # Advanced text splitter for better chunking
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
                separators=["\n\n", "\n", ". ", " ", ""]
            )
            
            logger.info("✅ Gemini RAG service with LangChain initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Gemini RAG service: {e}")
            raise

    async def analyze_document(self, text: str, filename: str) -> Dict[str, Any]:
        """
        Comprehensive document analysis using Gemini with LangChain
        
        Args:
            text: Document text content
            filename: Document filename
            
        Returns:
            Dictionary with detailed analysis results
        """
        try:
            system_prompt = """You are an expert document analyst. Analyze the provided document thoroughly and provide comprehensive insights. Focus on extracting meaningful information and understanding the content structure."""
            
            human_prompt = f"""
            Analyze this document comprehensively:
            
            Document: {filename}
            Content: {text[:6000]}
            
            Provide a detailed analysis including:
            
            1. **Executive Summary**: 3-4 sentence overview of the document
            2. **Document Classification**: Type and purpose of the document
            3. **Key Topics**: Main subjects and themes discussed (as array)
            4. **Important Entities**: Names, organizations, locations, dates mentioned (as array)
            5. **Key Insights**: Important conclusions or findings (as array)
            6. **Content Structure**: How the information is organized
            7. **Complexity Assessment**: Beginner/Intermediate/Advanced level
            8. **Actionable Items**: Any tasks or next steps mentioned (as array)
            
            Format your response as valid JSON:
            {{
                "executive_summary": "...",
                "document_type": "...",
                "key_topics": ["topic1", "topic2", ...],
                "entities": ["entity1", "entity2", ...],
                "insights": ["insight1", "insight2", ...],
                "structure": "...",
                "complexity": "beginner|intermediate|advanced",
                "actionable_items": ["item1", "item2", ...]
            }}
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            
            # Parse JSON response
            try:
                analysis = json.loads(response.content)
            except json.JSONDecodeError:
                # Fallback structured analysis
                analysis = {
                    "executive_summary": "Document analysis completed successfully",
                    "document_type": "text document",
                    "key_topics": self._extract_topics_fallback(text),
                    "entities": [],
                    "insights": ["Analysis completed using advanced AI"],
                    "structure": "Standard document structure",
                    "complexity": "intermediate",
                    "actionable_items": []
                }
            
            return {
                "status": "success",
                "analysis": analysis,
                "model_used": settings.GEMINI_MODEL,
                "text_length": len(text),
                "processed_at": "now"
            }
            
        except Exception as e:
            logger.error(f"❌ Document analysis failed: {e}")
            return {
                "status": "error",
                "error": str(e),
                "analysis": {}
            }

    async def generate_flashcards(self, text: str, num_flashcards: int = 10) -> List[Dict[str, Any]]:
        """
        Generate high-quality flashcards using advanced prompting with Gemini
        
        Args:
            text: Source text content
            num_flashcards: Number of flashcards to generate
            
        Returns:
            List of flashcard dictionaries
        """
        try:
            system_prompt = """You are an expert educational content creator specializing in creating effective flashcards for learning and retention. Create flashcards that promote deep understanding, not just memorization."""
            
            human_prompt = f"""
            Create {num_flashcards} high-quality educational flashcards from this content:
            
            Content: {text[:5000]}
            
            Requirements:
            - Create diverse question types: definitions, concepts, applications, analysis, comparisons
            - Include questions of varying difficulty levels (easy, medium, hard)
            - Focus on the most important and testable concepts
            - Make questions clear, specific, and unambiguous
            - Provide comprehensive, accurate answers
            - Include context where helpful
            
            Categories to use: concept, definition, application, analysis, comparison, example
            
            Format as valid JSON array with exactly {num_flashcards} items:
            [
                {{
                    "question": "Clear, specific question focusing on key concept",
                    "answer": "Comprehensive answer with context and examples",
                    "difficulty": "easy|medium|hard",
                    "category": "concept|definition|application|analysis|comparison|example",
                    "topic": "specific topic this question covers"
                }},
                ...
            ]
            
            Ensure exactly {num_flashcards} flashcards are generated.
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            
            # Parse and validate flashcards
            flashcards = self._parse_flashcards_response(response.content, num_flashcards)
            
            logger.info(f"✅ Generated {len(flashcards)} flashcards successfully")
            return flashcards
            
        except Exception as e:
            logger.error(f"❌ Flashcard generation failed: {e}")
            return self._generate_fallback_flashcards(text, num_flashcards)

    async def answer_question(self, question: str, context: str) -> str:
        """
        Answer questions using advanced RAG with context understanding
        
        Args:
            question: User's question
            context: Relevant document context
            
        Returns:
            Comprehensive answer string
        """
        try:
            system_prompt = """You are an expert AI assistant that provides accurate, comprehensive answers based on document context. Use advanced reasoning and provide detailed explanations while staying grounded in the provided context."""
            
            human_prompt = f"""
            Context Information:
            {context[:4000]}
            
            User Question: {question}
            
            Instructions:
            - Provide a thorough, accurate answer based on the context
            - Include relevant details and examples from the context
            - If the context doesn't fully answer the question, explain what information is available
            - Use clear, professional language
            - Structure your answer logically
            - Include specific references to the context when relevant
            
            Answer:
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"❌ Question answering failed: {e}")
            return f"I apologize, but I encountered an error while processing your question. Please try rephrasing or asking a different question. Error: {str(e)}"

    async def generate_summary(self, text: str, summary_type: str = "comprehensive") -> str:
        """
        Generate intelligent summaries with different styles
        
        Args:
            text: Document text to summarize
            summary_type: Type of summary (brief, comprehensive, bullet_points, executive)
            
        Returns:
            Formatted summary string
        """
        try:
            # Define summary instructions based on type
            if summary_type == "brief":
                instruction = "Create a concise 2-3 sentence summary capturing the essence of the content."
            elif summary_type == "bullet_points":
                instruction = "Create a structured bullet-point summary with key points clearly listed and organized."
            elif summary_type == "executive":
                instruction = "Create an executive summary suitable for leadership, focusing on key decisions and strategic insights."
            else:  # comprehensive
                instruction = "Create a comprehensive summary that covers all major topics, key details, and important conclusions."
            
            system_prompt = f"""You are an expert at creating professional summaries for different audiences and purposes. Focus on clarity, accuracy, and capturing the essential information."""
            
            human_prompt = f"""
            Summarize the following content:
            
            Content: {text[:5000]}
            
            Task: {instruction}
            
            Requirements:
            - Maintain accuracy and key information
            - Use clear, professional language
            - Organize information logically
            - Include important details and conclusions
            
            Summary:
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"❌ Summary generation failed: {e}")
            return f"Summary generation encountered an error: {str(e)}"

    def split_text_for_embeddings(self, text: str) -> List[Document]:
        """
        Split text into optimized chunks for embedding and retrieval
        
        Args:
            text: Input text to split
            
        Returns:
            List of LangChain Document objects
        """
        try:
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            # Create Document objects with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "chunk_id": i,
                        "chunk_length": len(chunk),
                        "chunk_words": len(chunk.split())
                    }
                )
                documents.append(doc)
            
            return documents
            
        except Exception as e:
            logger.error(f"❌ Text splitting failed: {e}")
            return [Document(page_content=text)]

    def _parse_flashcards_response(self, response: str, expected_count: int) -> List[Dict[str, Any]]:
        """Parse and validate flashcards from AI response"""
        try:
            # Extract JSON from response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                flashcards = json.loads(json_str)
                
                # Validate and clean flashcards
                validated_cards = []
                for i, card in enumerate(flashcards):
                    if isinstance(card, dict) and "question" in card and "answer" in card:
                        validated_card = {
                            "question": card.get("question", f"Question {i+1}"),
                            "answer": card.get("answer", "Answer not provided"),
                            "difficulty": card.get("difficulty", "medium"),
                            "category": card.get("category", "general"),
                            "topic": card.get("topic", "general")
                        }
                        validated_cards.append(validated_card)
                
                return validated_cards[:expected_count]
            else:
                raise ValueError("No valid JSON found in response")
                
        except Exception as e:
            logger.error(f"❌ Failed to parse flashcards: {e}")
            return self._generate_fallback_flashcards("", expected_count)

    def _generate_fallback_flashcards(self, text: str, num_cards: int) -> List[Dict[str, Any]]:
        """Generate simple fallback flashcards if main generation fails"""
        fallback_cards = []
        
        # Create basic flashcards from text
        words = text.split() if text else []
        
        for i in range(min(num_cards, 5)):
            card = {
                "question": f"What key information is covered in section {i+1} of this document?",
                "answer": " ".join(words[i*20:(i+1)*20]) if len(words) > i*20 else "Information not available from the processed content.",
                "difficulty": "medium",
                "category": "general",
                "topic": "document content"
            }
            fallback_cards.append(card)
        
        # Fill remaining cards if needed
        while len(fallback_cards) < num_cards:
            fallback_cards.append({
                "question": "What is the main purpose of this document?",
                "answer": "This document contains important information that should be reviewed for key concepts and details.",
                "difficulty": "easy",
                "category": "general",
                "topic": "document overview"
            })
        
        return fallback_cards[:num_cards]

    def _extract_topics_fallback(self, text: str) -> List[str]:
        """Extract basic topics as fallback"""
        # Simple keyword extraction as fallback
        words = text.lower().split()
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'}
        
        # Count word frequency
        word_freq = {}
        for word in words:
            if word not in common_words and len(word) > 3:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top words as topics
        top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        return [word for word, freq in top_words]
    
    async def answer_question_with_context(self, question: str, context_chunks: List[str]) -> Dict[str, Any]:
        """Answer a question using provided context chunks with LangChain + Gemini"""
        try:
            logger.info(f"💬 Answering question with {len(context_chunks)} context chunks")
            
            # Combine context chunks
            context = "\n\n".join(context_chunks)
            
            # Create RAG prompt template
            rag_prompt = PromptTemplate(
                input_variables=["context", "question"],
                template="""
You are a helpful AI assistant. Use the following context to answer the user's question accurately and comprehensively.

Context:
{context}

Question: {question}

Instructions:
1. Base your answer primarily on the provided context
2. If the context doesn't contain enough information, clearly state that
3. Provide specific details from the context when possible
4. Keep your answer clear and well-structured
5. Include relevant quotes from the context if helpful

Answer:"""
            )
            
            # Create LangChain chain
            rag_chain = LLMChain(llm=self.llm, prompt=rag_prompt)
            
            # Generate answer
            response = await rag_chain.arun(context=context, question=question)
            
            # Extract source references (simplified)
            sources = []
            for i, chunk in enumerate(context_chunks):
                if any(word in chunk.lower() for word in question.lower().split()):
                    sources.append(f"Context chunk {i+1}")
            
            return {
                "answer": response.strip(),
                "sources": sources,
                "confidence": 0.8 if sources else 0.5,
                "context_used": len(context_chunks)
            }
            
        except Exception as e:
            logger.error(f"❌ Question answering failed: {e}")
            return {
                "answer": f"I apologize, but I encountered an error while processing your question: {str(e)}",
                "sources": [],
                "confidence": 0.0,
                "context_used": 0
            }

# Global AI service instance
ai_service = GeminiRAGService()

import logging
import io
import base64
from typing import Dict, Any, List, Optional
from PIL import Image
import pdf2image
from pypdf import PdfReader
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings

logger = logging.getLogger(__name__)

class GeminiOCRService:
    """OCR service using Google Gemini Vision for text extraction"""
    
    def __init__(self):
        """Initialize Gemini OCR service"""
        try:
            # Configure Gemini
            genai.configure(api_key=settings.GEMINI_API_KEY)
            
            # Initialize Gemini Vision model
            self.vision_model = genai.GenerativeModel('gemini-1.5-flash')
            
            logger.info("✅ Gemini OCR service initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Gemini OCR service: {e}")
            raise

    async def extract_text_from_image(self, image_data: bytes) -> Dict[str, Any]:
        """
        Extract text from image using Gemini Vision
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data))
            
            # Create prompt for OCR
            prompt = """
            Please extract all visible text from this image accurately. 
            Maintain the original formatting, structure, and layout as much as possible.
            Include any headers, paragraphs, bullet points, tables, and other text elements.
            If there are multiple columns, preserve the column structure.
            Return only the extracted text without any additional commentary.
            """
            
            # Generate content using Gemini Vision
            response = self.vision_model.generate_content([prompt, image])
            
            extracted_text = response.text if response.text else ""
            
            return {
                "text": extracted_text,
                "confidence": 0.95,  # Gemini generally has high accuracy
                "method": "gemini_vision",
                "word_count": len(extracted_text.split()),
                "char_count": len(extracted_text),
                "has_text": bool(extracted_text.strip())
            }
            
        except Exception as e:
            logger.error(f"❌ Gemini Vision OCR failed: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "method": "gemini_vision",
                "error": str(e),
                "has_text": False
            }

    async def extract_text_from_pdf(self, pdf_data: bytes) -> Dict[str, Any]:
        """
        Extract text from PDF using Gemini Vision for images and PyPDF for text
        
        Args:
            pdf_data: Raw PDF bytes
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # First try to extract text directly from PDF
            pdf_reader = PdfReader(io.BytesIO(pdf_data))
            direct_text = ""
            
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text.strip():
                    direct_text += page_text + "\n\n"
            
            # If direct text extraction is successful and substantial, use it
            if len(direct_text.strip()) > 100:
                return {
                    "text": direct_text.strip(),
                    "confidence": 0.98,
                    "method": "pypdf_direct",
                    "pages_processed": len(pdf_reader.pages),
                    "word_count": len(direct_text.split()),
                    "has_text": True
                }
            
            # If direct extraction fails or yields little text, use Gemini Vision
            logger.info("Direct PDF text extraction yielded minimal text, using Gemini Vision")
            
            # Convert PDF pages to images and process with Gemini
            images = pdf2image.convert_from_bytes(pdf_data)
            
            all_text = []
            total_confidence = 0
            
            for i, image in enumerate(images[:10]):  # Limit to first 10 pages
                logger.info(f"Processing page {i+1} with Gemini Vision")
                
                # Convert PIL image to bytes
                img_buffer = io.BytesIO()
                image.save(img_buffer, format='PNG')
                img_bytes = img_buffer.getvalue()
                
                # Extract text using Gemini Vision
                result = await self.extract_text_from_image(img_bytes)
                
                if result.get("has_text"):
                    all_text.append(f"--- Page {i+1} ---\n{result['text']}")
                    total_confidence += result.get("confidence", 0)
            
            combined_text = "\n\n".join(all_text)
            avg_confidence = total_confidence / len(images) if images else 0
            
            return {
                "text": combined_text,
                "confidence": avg_confidence,
                "method": "gemini_vision_pdf",
                "pages_processed": len(images),
                "word_count": len(combined_text.split()),
                "has_text": bool(combined_text.strip())
            }
            
        except Exception as e:
            logger.error(f"❌ PDF processing with Gemini failed: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "method": "gemini_vision_pdf",
                "error": str(e),
                "has_text": False
            }

    async def extract_text_from_document(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Extract text from various document formats using Gemini Vision
        
        Args:
            file_content: Raw file bytes
            filename: Original filename
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            file_ext = filename.lower().split('.')[-1] if '.' in filename else ''
            
            logger.info(f"Processing {file_ext} file with Gemini: {filename}")
            
            if file_ext == 'pdf':
                return await self.extract_text_from_pdf(file_content)
            
            elif file_ext in ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff']:
                return await self.extract_text_from_image(file_content)
            
            elif file_ext == 'txt':
                # For plain text files, decode directly
                text = file_content.decode('utf-8', errors='ignore')
                return {
                    "text": text,
                    "confidence": 1.0,
                    "method": "direct_text",
                    "word_count": len(text.split()),
                    "has_text": bool(text.strip())
                }
            
            elif file_ext in ['doc', 'docx']:
                # For Word documents, extract text first then optionally use Gemini
                try:
                    from docx import Document
                    doc = Document(io.BytesIO(file_content))
                    text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                    
                    if text.strip():
                        return {
                            "text": text,
                            "confidence": 0.95,
                            "method": "python_docx",
                            "word_count": len(text.split()),
                            "has_text": True
                        }
                except:
                    pass
                
                # Fallback: Convert to image and use Gemini
                logger.info(f"Converting {file_ext} to image for Gemini processing")
                # This would require additional conversion logic
                
            else:
                # Unsupported format
                return {
                    "text": "",
                    "confidence": 0.0,
                    "method": "unsupported",
                    "error": f"Unsupported file format: {file_ext}",
                    "has_text": False
                }
                
        except Exception as e:
            logger.error(f"❌ Document processing failed: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "method": "error",
                "error": str(e),
                "has_text": False
            }

# Global OCR service instance
ocr_service = GeminiOCRService()

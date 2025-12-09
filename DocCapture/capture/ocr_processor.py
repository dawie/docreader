"""
OCR Processor for document text extraction using pytesseract.
"""
import os
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
from django.conf import settings


class OCRProcessor:
    """Handles OCR processing for various document formats."""
    
    def __init__(self):
        """Initialize OCR processor with Tesseract configuration."""
        if settings.TESSERACT_CMD:
            pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
    
    def extract_text(self, file_path):
        """
        Extract text from a document (PDF, JPG, PNG).
        
        Args:
            file_path (str): Path to the document file
            
        Returns:
            str: Extracted text from the document
        """
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_extension == '.pdf':
                return self._extract_from_pdf(file_path)
            elif file_extension in ['.jpg', '.jpeg', '.png']:
                return self._extract_from_image(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        except Exception as e:
            raise Exception(f"OCR processing failed: {str(e)}")
    
    def _extract_from_pdf(self, pdf_path):
        """
        Extract text from PDF by converting to images first.
        
        Args:
            pdf_path (str): Path to PDF file
            
        Returns:
            str: Extracted text from all pages
        """
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path)
            
            # Extract text from each page
            text_parts = []
            for i, image in enumerate(images):
                text = pytesseract.image_to_string(image)
                text_parts.append(f"--- Page {i+1} ---\n{text}")
            
            return "\n\n".join(text_parts)
        except Exception as e:
            raise Exception(f"PDF OCR failed: {str(e)}")
    
    def _extract_from_image(self, image_path):
        """
        Extract text from image file.
        
        Args:
            image_path (str): Path to image file
            
        Returns:
            str: Extracted text
        """
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            raise Exception(f"Image OCR failed: {str(e)}")
    
    def get_confidence(self, file_path):
        """
        Get OCR confidence scores for the document.
        
        Args:
            file_path (str): Path to the document file
            
        Returns:
            dict: Confidence data from OCR
        """
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_extension in ['.jpg', '.jpeg', '.png']:
                image = Image.open(file_path)
                data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                return data
            else:
                return {}
        except Exception as e:
            return {}

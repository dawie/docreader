"""
Base document template class and utilities for document generation.
"""
from abc import ABC, abstractmethod
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw, ImageFilter
import random
import os
from typing import Tuple, Dict, Any
import io
import json
from datetime import date, datetime


class DocumentTemplate(ABC):
    """Base class for all document templates."""
    
    # Available font families with their variants
    FONT_FAMILIES = {
        'Helvetica': {
            'regular': 'Helvetica',
            'bold': 'Helvetica-Bold',
            'italic': 'Helvetica-Oblique'
        },
        'Times': {
            'regular': 'Times-Roman',
            'bold': 'Times-Bold',
            'italic': 'Times-Italic'
        },
        'Courier': {
            'regular': 'Courier',
            'bold': 'Courier-Bold',
            'italic': 'Courier-Oblique'
        }
    }
    
    def __init__(self, faker_instance):
        """
        Initialize document template.
        
        Args:
            faker_instance: Faker instance for generating synthetic data
        """
        self.fake = faker_instance
        self.page_size = A4
        self.width, self.height = self.page_size
        self.font_family = random.choice(list(self.FONT_FAMILIES.keys()))
        
    @abstractmethod
    def generate_data(self) -> Dict[str, Any]:
        """Generate synthetic data for the document."""
        pass
    
    @abstractmethod
    def draw_content(self, c: canvas.Canvas, data: Dict[str, Any]):
        """Draw document content on canvas."""
        pass
    
    def get_font(self, variant: str = 'regular') -> str:
        """
        Get font name for the current font family.
        
        Args:
            variant: Font variant ('regular', 'bold', 'italic')
            
        Returns:
            Font name string
        """
        return self.FONT_FAMILIES[self.font_family].get(variant, self.FONT_FAMILIES[self.font_family]['regular'])
    
    def add_noise(self, image_path: str) -> str:
        """
        Add noise to simulate scanned document.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Path to the noised image
        """
        img = Image.open(image_path)
        
        # Random rotation (-2 to 2 degrees)
        angle = random.uniform(-2, 2)
        img = img.rotate(angle, fillcolor='white', expand=False)
        
        # Add slight blur
        if random.random() > 0.5:
            img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.1, 0.5)))
        
        # Add noise
        if random.random() > 0.3:
            pixels = img.load()
            for i in range(img.size[0]):
                for j in range(img.size[1]):
                    if random.random() > 0.99:  # 1% noise
                        noise = random.randint(-20, 20)
                        if isinstance(pixels[i, j], tuple):
                            pixels[i, j] = tuple(max(0, min(255, c + noise)) for c in pixels[i, j])
        
        img.save(image_path)
        img.save(image_path)
        return image_path
    
    def save_metadata(self, output_dir: str, filename: str, data: Dict[str, Any]) -> str:
        """
        Save generation data as JSON metadata (Ground Truth).
        
        Args:
            output_dir: Directory to save the file
            filename: Base filename
            data: The dictionary of data to save
            
        Returns:
            Path to the saved JSON file
        """
        json_path = os.path.join(output_dir, f"{filename}.json")
        
        def json_serial(obj):
            """JSON serializer for objects not serializable by default json code"""
            if isinstance(obj, (datetime, date)):
                return obj.isoformat()
            raise TypeError (f"Type {type(obj)} is not serializable")

        with open(json_path, 'w') as f:
            json.dump(data, f, default=json_serial, indent=2)
            
        return json_path
    
    def create_pdf(self, output_path: str, data: Dict[str, Any] = None, apply_variations: bool = True) -> str:
        """
        Create PDF document.
        
        Args:
            output_path: Path to save the PDF
            apply_variations: Whether to apply styling variations
            
        Returns:
            Path to the created PDF
        """
        c = canvas.Canvas(output_path, pagesize=self.page_size)
        
        # Generate data if not provided
        if data is None:
            data = self.generate_data()
        
        # Draw content
        self.draw_content(c, data)
        
        # Save PDF
        c.save()
        
        return output_path
    
    def convert_to_image(self, pdf_path: str, output_format: str = 'png', 
                        apply_noise: bool = True) -> str:
        """
        Convert PDF to image format.
        
        Args:
            pdf_path: Path to the PDF file
            output_format: Output format (png or jpg)
            apply_noise: Whether to apply noise to simulate scanning
            
        Returns:
            Path to the created image
        """
        import fitz  # PyMuPDF
        
        # Open PDF
        doc = fitz.open(pdf_path)
        page = doc[0]
        
        # Render at high resolution
        mat = fitz.Matrix(2, 2)  # 2x zoom for better quality
        pix = page.get_pixmap(matrix=mat)
        
        # Save as image
        image_path = pdf_path.replace('.pdf', f'.{output_format}')
        pix.save(image_path)
        doc.close()
        
        # Apply noise if requested
        if apply_noise:
            self.add_noise(image_path)
        
        return image_path
    
    def generate(self, output_dir: str, filename: str, 
                output_format: str = 'pdf', apply_variations: bool = True) -> str:
        """
        Generate complete document.
        
        Args:
            output_dir: Directory to save the document
            filename: Base filename (without extension)
            output_format: Output format (pdf, png, jpg)
            apply_variations: Whether to apply styling variations
            
        Returns:
            Path to the generated document
        """
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Create PDF first
        # Generate data first
        data = self.generate_data()
        
        # Save Metadata (Ground Truth)
        self.save_metadata(output_dir, filename, data)

        # Create PDF
        pdf_path = os.path.join(output_dir, f"{filename}.pdf")
        self.create_pdf(pdf_path, data, apply_variations)
        
        # Convert to image if needed
        if output_format in ['png', 'jpg']:
            final_path = self.convert_to_image(pdf_path, output_format, apply_variations)
            # Optionally remove PDF
            if output_format != 'pdf':
                os.remove(pdf_path)
            return final_path
        
        return pdf_path


def format_currency(amount: float, currency: str = 'AUD') -> str:
    """Format currency amount."""
    return f"${amount:,.2f} {currency}"


def format_date(date_obj, format_str: str = '%d/%m/%Y') -> str:
    """Format date object."""
    return date_obj.strftime(format_str)

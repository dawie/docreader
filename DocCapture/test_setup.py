"""
Test script to validate the DocCapture setup and functionality.
"""
import os
import sys
from pathlib import Path

# Add project to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'doc_capture_project.settings')
import django
django.setup()

from django.conf import settings
from capture.ocr_processor import OCRProcessor
from capture.ai_extractor import AIExtractor


def test_environment():
    """Test environment configuration."""
    print("=" * 60)
    print("TESTING ENVIRONMENT CONFIGURATION")
    print("=" * 60)
    
    tests_passed = 0
    tests_failed = 0
    
    # Check AI Provider
    print(f"\n✓ AI Provider: {settings.AI_PROVIDER}")
    
    # Check API Keys
    if settings.AI_PROVIDER == 'gemini':
        if settings.GEMINI_API_KEY:
            print(f"✓ Gemini API Key: {'*' * 20}{settings.GEMINI_API_KEY[-4:]}")
            tests_passed += 1
        else:
            print("✗ Gemini API Key: NOT SET")
            tests_failed += 1
    elif settings.AI_PROVIDER == 'openai':
        if settings.OPENAI_API_KEY:
            print(f"✓ OpenAI API Key: {'*' * 20}{settings.OPENAI_API_KEY[-4:]}")
            tests_passed += 1
        else:
            print("✗ OpenAI API Key: NOT SET")
            tests_failed += 1
    
    # Check Tesseract
    try:
        import pytesseract
        version = pytesseract.get_tesseract_version()
        print(f"✓ Tesseract OCR: v{version}")
        tests_passed += 1
    except Exception as e:
        print(f"✗ Tesseract OCR: NOT FOUND - {str(e)}")
        tests_failed += 1
    
    # Check required packages
    required_packages = [
        'django',
        'pytesseract',
        'PIL',
        'pdf2image',
        'dotenv'
    ]
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ Package '{package}': INSTALLED")
            tests_passed += 1
        except ImportError:
            print(f"✗ Package '{package}': NOT INSTALLED")
            tests_failed += 1
    
    print(f"\n{'=' * 60}")
    print(f"Environment Tests: {tests_passed} passed, {tests_failed} failed")
    print(f"{'=' * 60}\n")
    
    return tests_failed == 0


def test_ocr():
    """Test OCR functionality."""
    print("=" * 60)
    print("TESTING OCR PROCESSOR")
    print("=" * 60)
    
    try:
        processor = OCRProcessor()
        print("✓ OCR Processor initialized successfully")
        return True
    except Exception as e:
        print(f"✗ OCR Processor initialization failed: {str(e)}")
        return False


def test_ai_extractor():
    """Test AI extractor functionality."""
    print("\n" + "=" * 60)
    print("TESTING AI EXTRACTOR")
    print("=" * 60)
    
    try:
        extractor = AIExtractor()
        print(f"✓ AI Extractor initialized successfully ({settings.AI_PROVIDER})")
        
        # Test with sample text
        sample_text = """
        PAYSLIP
        Employee: John Doe
        Address: 123 Main Street, Sydney NSW 2000
        Employer: ABC Corporation
        ABN: 12 345 678 901
        
        Pay Period: 01/01/2024 - 31/01/2024
        Gross Pay: $7,083.33
        Net Pay: $5,234.56
        """
        
        print("\nTesting field extraction with sample text...")
        result = extractor.extract_fields(sample_text)
        
        print("✓ Field extraction completed")
        print(f"\nExtracted fields:")
        for key, value in result.items():
            if value and not key.startswith('_'):
                print(f"  - {key}: {value}")
        
        return True
    except Exception as e:
        print(f"✗ AI Extractor failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("AI DOCUMENT CAPTURE - SETUP VALIDATION")
    print("=" * 60 + "\n")
    
    env_ok = test_environment()
    ocr_ok = test_ocr()
    ai_ok = test_ai_extractor()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    
    if env_ok and ocr_ok and ai_ok:
        print("✓ All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Run: python manage.py migrate")
        print("2. Run: python manage.py runserver")
        print("3. Open: http://localhost:8000")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("\nCommon fixes:")
        print("- Install Tesseract OCR")
        print("- Set API keys in .env file")
        print("- Install missing packages: pip install -r requirements.txt")
    
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()

"""
Views for document upload, processing, and field extraction.
"""
import os
import time
import tempfile
import traceback
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from .ocr_processor import OCRProcessor
from .ai_extractor import AIExtractor


def index(request):
    """Home page redirects to upload."""
    return render(request, 'upload.html')


@require_http_methods(["GET", "POST"])
def upload_view(request):
    """
    Handle document upload and processing with UI.
    
    GET: Display upload form
    POST: Process uploaded document and show prefilled form
    """
    if request.method == 'GET':
        return render(request, 'upload.html')
    
    # Handle POST request
    if 'document' not in request.FILES:
        return render(request, 'upload.html', {
            'error': 'No document uploaded. Please select a file.'
        })
    
    uploaded_file = request.FILES['document']
    
    # Validate file type
    allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
    
    if file_extension not in allowed_extensions:
        return render(request, 'upload.html', {
            'error': f'Invalid file type. Allowed types: {", ".join(allowed_extensions)}'
        })
    
    try:
        # Process the document
        start_time = time.time()
        extracted_data = process_document(uploaded_file)
        processing_time = time.time() - start_time
        
        # Store processing time in extracted data
        extracted_data['processing_time'] = round(processing_time, 2)
        
        # Render review page with prefilled form
        return render(request, 'review.html', {
            'data': extracted_data,
            'filename': uploaded_file.name,
            'processing_time': round(processing_time, 2)
        })
        
    except Exception as e:
        print(f"ERROR Processing Document: {str(e)}")
        traceback.print_exc()
        return render(request, 'upload.html', {
            'error': f'Processing failed: {str(e)}'
        })


@csrf_exempt
@require_http_methods(["POST"])
def api_extract(request):
    """
    API endpoint for document extraction.
    
    POST /api/extract
    Form data: document (file)
    
    Returns:
        JSON response with extracted fields
    """
    if 'document' not in request.FILES:
        return JsonResponse({
            'success': False,
            'error': 'No document provided'
        }, status=400)
    
    uploaded_file = request.FILES['document']
    
    # Validate file type
    allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
    
    if file_extension not in allowed_extensions:
        return JsonResponse({
            'success': False,
            'error': f'Invalid file type. Allowed: {", ".join(allowed_extensions)}'
        }, status=400)
    
    try:
        # Process the document
        start_time = time.time()
        extracted_data = process_document(uploaded_file)
        processing_time = time.time() - start_time
        
        return JsonResponse({
            'success': True,
            'data': extracted_data,
            'processing_time': round(processing_time, 2)
        })
        
    except Exception as e:
        print(f"API ERROR: {str(e)}")
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["POST"])
def confirm_data(request):
    """
    Handle confirmation of reviewed data.
    
    POST: Receive confirmed/edited data from review form
    """
    # Extract form data
    confirmed_data = {}
    for key, value in request.POST.items():
        if key != 'csrfmiddlewaretoken':
            confirmed_data[key] = value
    
    return render(request, 'confirmation.html', {
        'data': confirmed_data
    })


def process_document(uploaded_file):
    """
    Process an uploaded document through OCR and AI extraction.
    
    Args:
        uploaded_file: Django UploadedFile object
        
    Returns:
        dict: Extracted and structured data
    """
    # Save file temporarily
    temp_path = None
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as temp_file:
            for chunk in uploaded_file.chunks():
                temp_file.write(chunk)
            temp_path = temp_file.name
        
        # Step 1: OCR Processing
        ocr_processor = OCRProcessor()
        ocr_text = ocr_processor.extract_text(temp_path)
        
        # Step 2: AI Field Extraction
        ai_extractor = AIExtractor()
        extracted_data = ai_extractor.extract_fields(ocr_text)
        validated_data = ai_extractor.validate_extraction(extracted_data)
        
        # Add OCR text for reference (optional)
        validated_data['ocr_text_debug'] = ocr_text[:500]  # First 500 chars
        
        return validated_data
        
    finally:
        # Clean up temporary file
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except:
                pass

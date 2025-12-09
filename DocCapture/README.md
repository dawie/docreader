# AI Document Capture & Prefill Web Application

A Django-based prototype that processes uploaded mortgage-related documents using OCR and Generative AI to automatically extract key data fields and prefill an editable form.

## Features

- 📄 **Document Upload**: Support for PDF, JPG, and PNG files
- 🔍 **OCR Processing**: Text extraction using pytesseract
- 🤖 **GenAI Field Extraction**: Structured data extraction using Gemini or OpenAI
- 📝 **Prefilled Forms**: Auto-populated editable fields for review
- ✅ **Confirmation Workflow**: Review, edit, and confirm extracted data
- 🔌 **API Endpoint**: `/api/extract` for automation testing

## Prerequisites

- Python 3.11 or higher
- Tesseract OCR installed on your system
- API key for Google Gemini or OpenAI

### Installing Tesseract OCR

**Windows:**
```bash
# Download and install from: https://github.com/UB-Mannheim/tesseract/wiki
# Add to PATH: C:\Program Files\Tesseract-OCR
```

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## Installation

1. **Clone or navigate to the project directory**
```bash
cd c:\Code\DocumentReader\DocCapture
```

2. **Create a virtual environment**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
Create a `.env` file in the project root:
```env
# Choose one AI provider
GEMINI_API_KEY=your_gemini_api_key_here
# OPENAI_API_KEY=your_openai_api_key_here

# AI Provider (gemini or openai)
AI_PROVIDER=gemini

# Tesseract path (Windows only, if not in PATH)
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

5. **Initialize Django project**
```bash
python manage.py migrate
```

6. **Run the development server**
```bash
python manage.py runserver
```

7. **Access the application**
Open your browser and navigate to: `http://localhost:8000`

## Usage

### Web Interface

1. Navigate to `http://localhost:8000/upload`
2. Upload a mortgage-related document (PDF, JPG, or PNG)
3. Wait for OCR and AI processing (≤10 seconds)
4. Review the prefilled form with extracted data
5. Edit any fields as needed
6. Confirm and submit

### API Endpoint

**POST** `/api/extract`

Upload a document and receive structured JSON data:

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "document=@/path/to/document.pdf"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "name": "John Doe",
    "address": "123 Main St, Sydney NSW 2000",
    "income": "85000",
    "employer": "ABC Corporation",
    "document_type": "payslip"
  },
  "processing_time": 8.5
}
```

## Project Structure

```
DocCapture/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (not in git)
├── README.md                # This file
├── doc_capture_project/     # Django project settings
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── capture/                 # Main application
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── ocr_processor.py     # OCR logic
│   ├── ai_extractor.py      # GenAI field extraction
│   └── templates/
│       ├── base.html
│       ├── upload.html
│       └── review.html
└── static/
    └── css/
        └── styles.css
```

## Architecture

```
[User Upload] 
    ↓
[Django Upload View] 
    ↓
[OCR Engine (pytesseract)] 
    ↓
[LLM Field Extraction (Gemini/OpenAI)] 
    ↓
[Prefilled Form Display] 
    ↓
[User Confirm] 
    ↓
[JSON Response]
```

## Acceptance Criteria

- ✅ Successfully extracts key fields (≥80% accuracy)
- ✅ Response time ≤10s per document
- ✅ UI pre-fills editable fields

## Success Metrics

| Metric | Target |
|--------|--------|
| Extraction accuracy | ≥80% |
| Avg. processing time | ≤10 seconds |
| Uptime | ≥99% (local test) |

## Out of Scope

- Persistent data storage (in-memory only)
- Authentication system
- Production-level scalability

## Development

This is a prototype application designed for testing and demonstration purposes.

## Integration with DocGenerator

This application works seamlessly with the **Mortgage Sample Document Generator** (PRD 1) to test OCR and AI extraction capabilities on synthetic documents.

## License

MIT License

# Quick Start Guide

## Step 1: Install Tesseract OCR

### Windows
1. Download Tesseract installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer and install to default location: `C:\Program Files\Tesseract-OCR`
3. Add to PATH or set in `.env` file

### macOS
```bash
brew install tesseract
```

### Linux
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

## Step 2: Set Up Python Environment

```bash
# Navigate to project directory
cd c:\Code\DocumentReader\DocCapture

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Step 3: Configure Environment Variables

Create a `.env` file in the project root:

```env
# AI Provider (gemini or openai)
AI_PROVIDER=gemini

# Google Gemini API Key
GEMINI_API_KEY=your_api_key_here

# OR OpenAI API Key
# OPENAI_API_KEY=your_api_key_here

# Tesseract path (Windows only, if not in PATH)
# TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe

# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here
```

### Getting API Keys

**Google Gemini:**
1. Visit: https://makersuite.google.com/app/apikey
2. Create a new API key
3. Copy and paste into `.env` file

**OpenAI:**
1. Visit: https://platform.openai.com/api-keys
2. Create a new API key
3. Copy and paste into `.env` file

## Step 4: Initialize Django

```bash
# Run migrations
python manage.py migrate

# (Optional) Create superuser for admin access
python manage.py createsuperuser
```

## Step 5: Run the Server

```bash
python manage.py runserver
```

Open your browser and navigate to: http://localhost:8000

## Testing the Application

### Web Interface
1. Go to http://localhost:8000/upload
2. Upload a test document
3. Wait for processing
4. Review and edit extracted fields
5. Confirm data

### API Endpoint

Test with curl:
```bash
curl -X POST http://localhost:8000/api/extract -F "document=@path/to/document.pdf"
```

Test with Python:
```python
import requests

url = "http://localhost:8000/api/extract"
files = {"document": open("path/to/document.pdf", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

## Troubleshooting

### Tesseract not found
- **Windows**: Set `TESSERACT_CMD` in `.env` file
- **macOS/Linux**: Ensure tesseract is in PATH

### API Key errors
- Verify your API key is correct in `.env` file
- Check that you have credits/quota available

### PDF processing errors
- Install poppler-utils:
  - **Windows**: Download from https://github.com/oschwartz10612/poppler-windows/releases
  - **macOS**: `brew install poppler`
  - **Linux**: `sudo apt-get install poppler-utils`

## Next Steps

- Test with documents from DocGenerator (PRD 1)
- Integrate with your testing workflow
- Customize field extraction prompts in `ai_extractor.py`
- Add additional document types as needed

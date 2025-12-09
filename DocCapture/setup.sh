#!/bin/bash
# Setup script for DocCapture application (macOS/Linux)

echo "========================================"
echo "AI Document Capture - Setup Script"
echo "========================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.11+ from https://www.python.org/"
    exit 1
fi

echo "[1/6] Python found"
python3 --version

# Create virtual environment
echo ""
echo "[2/6] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv venv
    echo "Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "[3/6] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[4/6] Installing dependencies..."
pip install -r requirements.txt

# Check for .env file
echo ""
echo "[5/6] Checking environment configuration..."
if [ -f ".env" ]; then
    echo ".env file found"
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "[IMPORTANT] Please edit .env file and add your API key:"
    echo "- For Gemini: https://makersuite.google.com/app/apikey"
    echo "- For OpenAI: https://platform.openai.com/api-keys"
    echo ""
fi

# Run migrations
echo ""
echo "[6/6] Running Django migrations..."
python manage.py migrate

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Install Tesseract OCR:"
echo "   - macOS: brew install tesseract"
echo "   - Linux: sudo apt-get install tesseract-ocr"
echo "2. Edit .env file and add your API key"
echo "3. Run validation: python test_setup.py"
echo "4. Start server: python manage.py runserver"
echo "5. Open browser: http://localhost:8000"
echo ""
echo "For detailed instructions, see QUICKSTART.md"
echo ""

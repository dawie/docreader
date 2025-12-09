# API Documentation

## Overview

The AI Document Capture API provides a RESTful endpoint for automated document processing and data extraction.

## Base URL

```
http://localhost:8000
```

## Authentication

No authentication required for this prototype.

## Endpoints

### 1. Extract Document Data

Extract structured data from uploaded documents using OCR and AI.

**Endpoint:** `/api/extract`

**Method:** `POST`

**Content-Type:** `multipart/form-data`

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| document | file | Yes | Document file (PDF, JPG, JPEG, PNG) |

**Request Example (curl):**

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "document=@/path/to/payslip.pdf"
```

**Request Example (Python):**

```python
import requests

url = "http://localhost:8000/api/extract"
files = {"document": open("payslip.pdf", "rb")}

response = requests.post(url, files=files)
data = response.json()

print(data)
```

**Request Example (JavaScript):**

```javascript
const formData = new FormData();
formData.append('document', fileInput.files[0]);

fetch('http://localhost:8000/api/extract', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data))
.catch(error => console.error('Error:', error));
```

**Success Response (200 OK):**

```json
{
  "success": true,
  "data": {
    "document_type": "payslip",
    "name": "John Doe",
    "address": "123 Main St, Sydney NSW 2000",
    "income": "85000",
    "employer": "ABC Corporation",
    "gross_pay": "7083.33",
    "net_pay": "5234.56",
    "period_start": "2024-01-01",
    "period_end": "2024-01-31"
  },
  "processing_time": 8.5
}
```

**Error Response (400 Bad Request):**

```json
{
  "success": false,
  "error": "No document provided"
}
```

**Error Response (500 Internal Server Error):**

```json
{
  "success": false,
  "error": "OCR processing failed: [error details]"
}
```

## Extracted Fields

The API attempts to extract the following fields from documents:

| Field | Type | Description |
|-------|------|-------------|
| document_type | string | Type of document (payslip, bank_statement, id_card, etc.) |
| name | string | Full name of the person |
| address | string | Full address |
| date_of_birth | string | Date of birth |
| income | string | Annual or monthly income/salary |
| employer | string | Employer name |
| abn | string | Australian Business Number |
| account_number | string | Bank account number |
| bsb | string | BSB number |
| license_number | string | Driver's license number |
| tax_file_number | string | Tax file number |
| period_start | string | Statement/payslip period start date |
| period_end | string | Statement/payslip period end date |
| gross_pay | string | Gross pay amount |
| net_pay | string | Net pay amount |
| phone | string | Phone number |
| email | string | Email address |

**Note:** Not all fields will be present in every response. Only fields that are successfully extracted from the document will be included.

## Rate Limits

No rate limits for this prototype version.

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request (invalid file type, missing document) |
| 500 | Internal Server Error (OCR/AI processing failed) |

## Processing Time

- Target: ≤10 seconds per document
- Actual time depends on document size and complexity
- Processing time is included in the response

## Supported File Formats

- PDF (.pdf)
- JPEG (.jpg, .jpeg)
- PNG (.png)

## File Size Limits

- Maximum file size: 10MB

## Example Integration

### Testing with DocGenerator

```python
import requests
import os

# Directory containing generated documents
doc_dir = "c:/Code/DocumentReader/DocGenerator/generated_docs"

# Process all PDFs in directory
for filename in os.listdir(doc_dir):
    if filename.endswith('.pdf'):
        filepath = os.path.join(doc_dir, filename)
        
        with open(filepath, 'rb') as f:
            files = {'document': f}
            response = requests.post(
                'http://localhost:8000/api/extract',
                files=files
            )
            
            result = response.json()
            if result['success']:
                print(f"✓ {filename}: {result['data']['document_type']}")
                print(f"  Processing time: {result['processing_time']}s")
            else:
                print(f"✗ {filename}: {result['error']}")
```

## Batch Processing

For batch processing multiple documents:

```python
import requests
import concurrent.futures

def process_document(filepath):
    with open(filepath, 'rb') as f:
        files = {'document': f}
        response = requests.post(
            'http://localhost:8000/api/extract',
            files=files
        )
        return response.json()

# Process documents in parallel
filepaths = ['doc1.pdf', 'doc2.pdf', 'doc3.pdf']

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(process_document, filepaths))

for result in results:
    print(result)
```

## Support

For issues or questions, refer to the main README.md file.

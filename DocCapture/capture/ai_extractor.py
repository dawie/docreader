"""
AI-powered field extraction from OCR text using GenAI models.
"""
import json
import os
from django.conf import settings


class AIExtractor:
    """Handles AI-powered field extraction from OCR text."""
    
    def __init__(self):
        """Initialize AI extractor with configured provider."""
        self.provider = settings.AI_PROVIDER
        
        if self.provider == 'gemini':
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        elif self.provider == 'openai':
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")
    
    def extract_fields(self, ocr_text):
        """
        Extract structured fields from OCR text using AI.
        
        Args:
            ocr_text (str): Raw text extracted from OCR
            
        Returns:
            dict: Structured data with extracted fields
        """
        prompt = self._build_extraction_prompt(ocr_text)
        
        try:
            if self.provider == 'gemini':
                return self._extract_with_gemini(prompt)
            elif self.provider == 'openai':
                return self._extract_with_openai(prompt)
        except Exception as e:
            raise Exception(f"AI extraction failed: {str(e)}")
    
    def _build_extraction_prompt(self, ocr_text):
        """
        Build the prompt for AI field extraction.
        
        Args:
            ocr_text (str): Raw OCR text
            
        Returns:
            str: Formatted prompt for AI model
        """
        return f"""You are an expert at extracting structured data from mortgage-related documents.

Analyze the following OCR text and extract relevant fields. The document could be a:
- Payslip
- Bank statement
- ID card (Driver's License)
- Utility bill
- Tax document
- Employment letter

Extract the following fields if present (return null if not found):
- document_type: Type of document (payslip, bank_statement, id_card, utility_bill, tax_document, employment_letter, other)
- name: Full name of the person
- address: Full address
- date_of_birth: Date of birth (if present)
- income: Annual or monthly income/salary
- employer: Employer name
- abn: Australian Business Number
- account_number: Bank account number (if present)
- bsb: BSB number (if present)
- license_number: Driver's license number (if present)
- tax_file_number: Tax file number (if present)
- period_start: Statement/payslip period start date
- period_end: Statement/payslip period end date
- gross_pay: Gross pay amount
- net_pay: Net pay amount
- phone: Phone number
- email: Email address

OCR Text:
{ocr_text}

Return ONLY a valid JSON object with the extracted fields. Do not include any explanation or markdown formatting.
Example format:
{{
    "document_type": "payslip",
    "name": "John Doe",
    "address": "123 Main St, Sydney NSW 2000",
    "income": "85000",
    "employer": "ABC Corporation",
    "gross_pay": "7083.33",
    "net_pay": "5234.56"
}}
"""
    
    def _extract_with_gemini(self, prompt):
        """
        Extract fields using Google Gemini.
        
        Args:
            prompt (str): Extraction prompt
            
        Returns:
            dict: Extracted fields
        """
        response = self.model.generate_content(prompt)
        text = response.text.strip()
        
        # Remove markdown code blocks if present
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
        
        text = text.strip()
        
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Fallback: try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            raise ValueError("Could not parse JSON from AI response")
    
    def _extract_with_openai(self, prompt):
        """
        Extract fields using OpenAI.
        
        Args:
            prompt (str): Extraction prompt
            
        Returns:
            dict: Extracted fields
        """
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert at extracting structured data from documents. Always return valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
        )
        
        text = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
        
        text = text.strip()
        
        return json.loads(text)
    
    def validate_extraction(self, extracted_data):
        """
        Validate and clean extracted data.
        
        Args:
            extracted_data (dict): Raw extracted data
            
        Returns:
            dict: Validated and cleaned data
        """
        # Ensure all values are strings or None
        cleaned = {}
        for key, value in extracted_data.items():
            if value is None or value == "null":
                cleaned[key] = None
            else:
                cleaned[key] = str(value).strip()
        
        return cleaned

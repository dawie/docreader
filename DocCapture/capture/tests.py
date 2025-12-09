"""
Unit tests for the capture application.
"""
from django.test import TestCase, Client
from django.urls import reverse
import os


class UploadViewTests(TestCase):
    """Tests for the upload view."""
    
    def setUp(self):
        self.client = Client()
    
    def test_upload_page_loads(self):
        """Test that upload page loads successfully."""
        response = self.client.get(reverse('upload'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Upload Document')
    
    def test_upload_without_file(self):
        """Test upload without file shows error."""
        response = self.client.post(reverse('upload'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No document uploaded')


class APIExtractTests(TestCase):
    """Tests for the API extract endpoint."""
    
    def setUp(self):
        self.client = Client()
    
    def test_api_extract_without_file(self):
        """Test API extract without file returns error."""
        response = self.client.post(reverse('api_extract'))
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('error', data)

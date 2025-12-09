"""
ASGI config for doc_capture_project project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'doc_capture_project.settings')

application = get_asgi_application()

"""
URL configuration for capture application.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_view, name='upload'),
    path('api/extract/', views.api_extract, name='api_extract'),
    path('confirm/', views.confirm_data, name='confirm'),
]

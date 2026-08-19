from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('export-pdf/<int:interview_id>/', views.export_pdf_view, name='export_pdf'),
]

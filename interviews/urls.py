from django.urls import path
from . import views

urlpatterns = [
    path('select/', views.select_role_view, name='select_role'),
    path('session/<int:interview_id>/', views.interview_session_view, name='interview_session'),
    path('report/<int:interview_id>/', views.interview_report_view, name='interview_report'),
]

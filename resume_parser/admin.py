from django.contrib import admin
from .models import Resume

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('user', 'resume_file', 'uploaded_at')
    search_fields = ('user__username', 'extracted_skills', 'parsed_text')
    list_filter = ('uploaded_at',)
    ordering = ('-uploaded_at',)

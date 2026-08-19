from django.db import models
from django.contrib.auth.models import User

class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    resume_file = models.FileField(upload_to='resumes/')
    parsed_text = models.TextField(blank=True, null=True)
    extracted_skills = models.TextField(blank=True, null=True)  # Comma-separated list or description
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - Resume ({self.uploaded_at.strftime('%Y-%m-%d %H:%M')})"

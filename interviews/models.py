from django.db import models
from django.contrib.auth.models import User

class JobRole(models.Model):
    title = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    key_skills = models.TextField(blank=True, null=True) 

    def __str__(self):
        return self.title


class Interview(models.Model):
    MODE_CHOICES = [
        ('technical', 'Technical Interview'),
        ('hr', 'HR Interview'),
        ('aptitude', 'Aptitude Test'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interviews')
    job_role = models.ForeignKey(JobRole, on_delete=models.CASCADE, related_name='interviews')
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    duration_seconds = models.IntegerField(default=0) 
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.job_role.title} ({self.get_mode_display()})"


class Question(models.Model):
    CATEGORY_CHOICES = [
        ('technical', 'Technical'),
        ('hr', 'HR'),
        ('aptitude', 'Aptitude'),
    ]
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium')

    def __str__(self):
        return f"Q: {self.question_text[:50]}..."


class Answer(models.Model):
    question = models.OneToOneField(Question, on_delete=models.CASCADE, related_name='answer')
    answer_text = models.TextField(blank=True, null=True)
    evaluation_score = models.IntegerField(blank=True, null=True) 
    evaluation_feedback = models.TextField(blank=True, null=True)  
    correct_answer = models.TextField(blank=True, null=True)
    explanation = models.TextField(blank=True, null=True)
    candidate_evaluation = models.TextField(blank=True, null=True)
    improvement_suggestion = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"A: {self.answer_text[:50] if self.answer_text else 'No Answer'}"


class InterviewEvaluation(models.Model):
    interview = models.OneToOneField(Interview, on_delete=models.CASCADE, related_name='evaluation')
    overall_score = models.IntegerField(default=0) 
    strengths = models.TextField(blank=True, null=True)
    weaknesses = models.TextField(blank=True, null=True)
    suggestions = models.TextField(blank=True, null=True)
    evaluated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Eval for {self.interview} - Score: {self.overall_score}"

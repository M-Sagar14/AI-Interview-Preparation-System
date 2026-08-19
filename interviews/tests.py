from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from .models import JobRole, Interview, Question, Answer, InterviewEvaluation
from resume_parser.models import Resume

class AIInterviewPrepTests(TestCase):
    def setUp(self):
        
        self.client = Client()
        
        
        self.user = User.objects.create_user(username='testcandidate', email='test@example.com', password='testpassword123')
        
        
        self.job_role = JobRole.objects.create(
            title="Django backend engineer",
            description="Builds APIs and manages DB schemas using Django.",
            key_skills="Python, Django, SQLite, REST"
        )

    def test_user_authentication(self):

        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        

        login_success = self.client.login(username='testcandidate', password='testpassword123')
        self.assertTrue(login_success)

    def test_dashboard_access_restricted_for_anonymous_user(self):
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_mock_interview_creation(self):
        self.client.login(username='testcandidate', password='testpassword123')
        
        
        response = self.client.get(reverse('select_role'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django backend engineer")

        
        post_data = {
            'role_id': self.job_role.id,
            'mode': 'technical'
        }
        response = self.client.post(reverse('select_role'), post_data)
        
        
        interview = Interview.objects.filter(user=self.user, job_role=self.job_role).first()
        self.assertIsNotNone(interview)
        self.assertEqual(interview.mode, 'technical')
        self.assertEqual(interview.status, 'pending')
        
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('interview_session', args=[interview.id]))

    def test_evaluation_and_scoring(self):
        self.client.login(username='testcandidate', password='testpassword123')
        
        
        interview = Interview.objects.create(
            user=self.user,
            job_role=self.job_role,
            mode='technical',
            status='pending',
            created_at=timezone.now()
        )
        
        q1 = Question.objects.create(interview=interview, question_text="What is Django ORM?", category="technical")
        q2 = Question.objects.create(interview=interview, question_text="What is a model?", category="technical")
        

        post_data = {
            f'answer_q{q1.id}': "Django ORM is a tool for database operations.",
            f'answer_q{q2.id}': "A model is the single, definitive source of information about your data."
        }
        
        response = self.client.post(reverse('interview_session', args=[interview.id]), post_data)
        
    
        interview.refresh_from_db()
        self.assertEqual(interview.status, 'completed')
        self.assertIsNotNone(interview.completed_at)
        
        evaluation = InterviewEvaluation.objects.filter(interview=interview).first()
        self.assertIsNotNone(evaluation)
        self.assertTrue(0 <= evaluation.overall_score <= 100)
        
    
        ans1 = Answer.objects.get(question=q1)
        self.assertEqual(ans1.answer_text, "Django ORM is a tool for database operations.")
        self.assertIsNotNone(ans1.evaluation_score)
        self.assertTrue(len(ans1.correct_answer) > 0)
        self.assertTrue(len(ans1.explanation) > 0)
        self.assertTrue(len(ans1.candidate_evaluation) > 0)
        self.assertTrue(len(ans1.improvement_suggestion) > 0)
        
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('interview_report', args=[interview.id]))

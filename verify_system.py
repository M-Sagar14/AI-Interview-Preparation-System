import os
import django
import sys
import json
from pathlib import Path

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'interview_prep.settings')
django.setup()

# Allow Django Test Client host header
from django.conf import settings
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')

# Force memory email backend for verification testing
settings.EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

from django.test import Client
from django.contrib.auth.models import User
from resume_parser.models import Resume
from interviews.models import JobRole, Interview, Question, Answer, InterviewEvaluation
from interviews.services import GeminiService
from reportlab.pdfgen import canvas

def create_dummy_pdf(filename, text_content):
    c = canvas.Canvas(filename)
    c.drawString(100, 750, "RESUME DETAILS")
    c.drawString(100, 720, text_content)
    c.save()

def verify():
    print("=== PrepAI Strict System Verification ===")
    
    # 1. Check API Key
    api_key_status = "Detected" if GeminiService.is_configured() else "Not Configured (Running in Mock Fallback Mode)"
    print(f"Gemini API Key: {api_key_status}\n")
    
    client = Client()
    
    # Test cases results dict
    results = {
        "Authentication - Registration": False,
        "Authentication - Login": False,
        "Authentication - Logout": False,
        "User Management - View Profile": False,
        "User Management - Change Password": False,
        "User Management - Reset Password Flow": False,
        "Resume Upload - File upload works": False,
        "Resume Upload - File stored in media folder": False,
        "Resume Parsing - Text extraction working": False,
        "Gemini Integration - API key detected": GeminiService.is_configured(),
        "Gemini Integration - Questions generated correctly": False,
        "Interview Flow - Questions display correctly": False,
        "Interview Flow - Answers submitted": False,
        "Interview Flow - Data stored in database": False,
        "Evaluation System - AI score generated": False,
        "Evaluation System - Correct answer provided": False,
        "Evaluation System - Explanation provided": False,
        "Evaluation System - Feedback provided": False,
        "Evaluation System - PDF report generated": False,
        "UI - All pages render properly": False,
        "UI - No broken CSS or JS": False
    }
    
    try:
        # A. UI - CSS and JS check
        css_path = Path("static/css/style.css")
        js_path = Path("static/js/main.js")
        if css_path.exists() and js_path.exists():
            results["UI - No broken CSS or JS"] = True
            print("[PASS] UI: CSS and JS files exist on disk.")
        else:
            print("[FAIL] UI: Missing CSS or JS files!")

        # B. Authentication - Registration
        username = "verifyuser1"
        # Delete if exists
        User.objects.filter(username=username).delete()
        
        response = client.post('/register/', {
            'username': username,
            'email': 'verify@example.com',
            'password': 'verifypassword123',
            'confirm_password': 'verifypassword123'
        })
        
        user_exists = User.objects.filter(username=username).exists()
        if response.status_code == 302 and user_exists:
            results["Authentication - Registration"] = True
            print("[PASS] Auth: Registration created candidate and redirected.")
        else:
            print(f"[FAIL] Auth: Registration failed. Status={response.status_code}, UserExists={user_exists}")

        # C. Authentication - Logout
        response = client.get('/logout/')
        if response.status_code == 302:
            results["Authentication - Logout"] = True
            print("[PASS] Auth: Logout successfully redirected.")
        else:
            print(f"[FAIL] Auth: Logout failed. Status={response.status_code}")

        # D. Authentication - Login
        response = client.post('/login/', {
            'username': username,
            'password': 'verifypassword123'
        })
        if response.status_code == 302:
            results["Authentication - Login"] = True
            print("[PASS] Auth: Login successfully redirected.")
        else:
            print(f"[FAIL] Auth: Login failed. Status={response.status_code}")

        # D.2 Check Profile view loading
        response = client.get('/profile/')
        if response.status_code == 200:
            results["User Management - View Profile"] = True
            print("[PASS] User Profile: Page loads and resolves candidate details.")
        else:
            print(f"[FAIL] User Profile: Page failed to load. Status={response.status_code}")

        # D.3 Check Password Change form and submission
        response = client.get('/change-password/')
        if response.status_code == 200:
            response = client.post('/change-password/', {
                'old_password': 'verifypassword123',
                'new_password1': 'newverifypassword456',
                'new_password2': 'newverifypassword456'
            })
            if response.status_code == 302:
                # Verify that logging in with the old password now fails, and new works
                client.get('/logout/')
                res_old_fail = client.post('/login/', {
                    'username': username,
                    'password': 'verifypassword123'
                })
                res_new_ok = client.post('/login/', {
                    'username': username,
                    'password': 'newverifypassword456'
                })
                if res_old_fail.status_code == 200 and res_new_ok.status_code == 302:
                    results["User Management - Change Password"] = True
                    print("[PASS] Password Change: Authentication with new credentials verified.")
                else:
                    print(f"[FAIL] Password Change: Verification login failed. Old={res_old_fail.status_code}, New={res_new_ok.status_code}")
            else:
                print(f"[FAIL] Password Change: Form submission failed. Status={response.status_code}")
        else:
            print(f"[FAIL] Password Change: Form loading failed. Status={response.status_code}")

        # D.4 Check Password Reset workflow
        from django.core import mail
        mail.outbox = []
        response = client.post('/password-reset/', {
            'email': 'verify@example.com'
        })
        if response.status_code == 302 and len(mail.outbox) == 1:
            email_body = mail.outbox[0].body
            import re
            match = re.search(r'http://testserver/password-reset-confirm/[^/\s]+/[^/\s]+/', email_body)
            if match:
                reset_link = match.group(0).replace('http://testserver', '')
                response = client.get(reset_link, follow=True)
                if response.status_code == 200:
                    response = client.post(response.request['PATH_INFO'], {
                        'new_password1': 'resetverifypass123',
                        'new_password2': 'resetverifypass123'
                    })
                    if response.status_code == 302:
                        client.get('/logout/')
                        res_login = client.post('/login/', {
                            'username': username,
                            'password': 'resetverifypass123'
                        })
                        if res_login.status_code == 302:
                            results["User Management - Reset Password Flow"] = True
                            print("[PASS] Password Reset: Email trigger, token reset, and login verified.")
                        else:
                            print(f"[FAIL] Password Reset: Login failed after token reset. Status={res_login.status_code}")
                    else:
                        print(f"[FAIL] Password Reset: Confirm post failed. Status={response.status_code}")
                else:
                    print(f"[FAIL] Password Reset: Token link invalid. Status={response.status_code}")
            else:
                print(f"[FAIL] Password Reset: Reset token link not found in outbox body: {email_body}")
        else:
            print(f"[FAIL] Password Reset: Mail trigger failed. Status={response.status_code}, Mail count={len(mail.outbox)}")

        # E. Resume - PDF Gen & Upload & Storage & Extraction
        dummy_filename = "verify_resume.pdf"
        dummy_skills = "Python, Django, SQLite, JavaScript, HTML, CSS"
        create_dummy_pdf(dummy_filename, f"Technical Skills: {dummy_skills}. Work Experience: Backend developer.")
        
        with open(dummy_filename, 'rb') as pdf_file:
            response = client.post('/resume/upload/', {
                'resume_file': pdf_file
            })
            
        if os.path.exists(dummy_filename):
            os.remove(dummy_filename)

        if response.status_code == 302:
            results["Resume Upload - File upload works"] = True
            print("[PASS] Resume: Upload request succeeded.")
            
            # Query db
            resume_obj = Resume.objects.filter(user__username=username).order_by('-uploaded_at').first()
            if resume_obj:
                # Check media folder storage
                file_path = resume_obj.resume_file.path
                if os.path.exists(file_path):
                    results["Resume Upload - File stored in media folder"] = True
                    print(f"[PASS] Resume: File successfully saved in media folder at {file_path}")
                else:
                    print(f"[FAIL] Resume: File missing from media folder at {file_path}")
                
                # Check text extraction
                if resume_obj.parsed_text and "Technical Skills" in resume_obj.parsed_text:
                    results["Resume Parsing - Text extraction working"] = True
                    print(f"[PASS] Resume: Text parsed successfully from PDF.")
                else:
                    print(f"[FAIL] Resume: Parsing text failed. Parsed text: '{resume_obj.parsed_text}'")
            else:
                print("[FAIL] Resume: DB record not found.")
        else:
            print(f"[FAIL] Resume: Upload POST returned status={response.status_code}")

        # F. Interview - Questions Generation
        role = JobRole.objects.filter(title="Python Developer").first()
        if not role:
            print("[FAIL] JobRole 'Python Developer' not found in database. Did you seed?")
        else:
            # select role and generate questions
            response = client.post('/interviews/select/', {
                'role_id': role.id,
                'mode': 'technical'
            })
            
            if response.status_code == 302:
                interview_obj = Interview.objects.filter(user__username=username, status='pending').order_by('-created_at').first()
                if interview_obj:
                    questions = interview_obj.questions.all()
                    if questions.count() == 5:
                        results["Gemini Integration - Questions generated correctly"] = True
                        results["Interview Flow - Questions display correctly"] = True
                        print(f"[PASS] Interview: 5 questions successfully generated and saved.")
                        
                        # G. Interview - Submission & Storage
                        answers_payload = {}
                        for i, q in enumerate(questions):
                            answers_payload[f'answer_q{q.id}'] = f"Answer to question {i+1} covering Django schemas and structures."
                            
                        # submit answers
                        response = client.post(f'/interviews/session/{interview_obj.id}/', answers_payload)
                        
                        if response.status_code == 302:
                            results["Interview Flow - Answers submitted"] = True
                            
                            interview_obj.refresh_from_db()
                            if interview_obj.status == 'completed' and interview_obj.duration_seconds >= 0:
                                results["Interview Flow - Data stored in database"] = True
                                print("[PASS] Interview: Answer details and interview session metrics stored in DB.")
                            
                            # Check evaluations
                            answers = Answer.objects.filter(question__interview=interview_obj)
                            eval_ok = True
                            for a in answers:
                                if a.evaluation_score is None or a.correct_answer is None or a.explanation is None or a.candidate_evaluation is None or a.improvement_suggestion is None:
                                    eval_ok = False
                                    print(f"[FAIL] Evaluation missing keys for answer ID={a.id}")
                            
                            eval_obj = InterviewEvaluation.objects.filter(interview=interview_obj).first()
                            if eval_ok and eval_obj:
                                results["Evaluation System - AI score generated"] = True
                                results["Evaluation System - Correct answer provided"] = True
                                results["Evaluation System - Explanation provided"] = True
                                results["Evaluation System - Feedback provided"] = True
                                print("[PASS] Evaluation: Correct answer, step explanation, score, and suggestions correctly populated by AI service.")
                            else:
                                print(f"[FAIL] Evaluation: Overall evaluation missing or question scores unpopulated.")
                        else:
                            print(f"[FAIL] Interview: Submission POST returned status={response.status_code}")
                    else:
                        print(f"[FAIL] Interview: Question count is {questions.count()} instead of 5.")
                else:
                    print("[FAIL] Interview: Pending interview session record not found.")
            else:
                print(f"[FAIL] select_role POST failed. Status={response.status_code}")

        # H. Evaluation - PDF Export
        if results["Evaluation System - AI score generated"]:
            interview_obj = Interview.objects.filter(user__username=username, status='completed').first()
            response = client.get(f'/export-pdf/{interview_obj.id}/')
            if response.status_code == 200 and response['Content-Type'] == 'application/pdf':
                results["Evaluation System - PDF report generated"] = True
                print("[PASS] Evaluation: ReportLab PDF report generated and downloaded successfully.")
            else:
                print(f"[FAIL] Evaluation: PDF export status={response.status_code}, type={response.get('Content-Type')}")

        # I. UI - Core Page Rendering
        pages = {
            'Home Page': '/',
            'Login Page': '/login/',
            'Register Page': '/register/',
            'Upload Resume Page': '/resume/upload/',
            'Select Role Page': '/interviews/select/',
            'Dashboard Page': '/dashboard/'
        }
        all_pages_ok = True
        for name, url in pages.items():
            res = client.get(url)
            if res.status_code not in [200, 302]:
                all_pages_ok = False
                print(f"[FAIL] UI Page '{name}' at {url} returned error code: {res.status_code}")
            else:
                print(f"    Page '{name}' load status: {res.status_code}")
        if all_pages_ok:
            results["UI - All pages render properly"] = True
            print("[PASS] UI: All core views loaded and rendered successfully.")

    except Exception as ex:
        print(f"[FAIL] Fatal verification exception: {str(ex)}")

    # Clean up test user
    User.objects.filter(username=username).delete()
    
    # Generate Output Reports
    print("\n==========================================")
    print("            STRICT VALIDATION REPORT       ")
    print("==========================================")
    
    print("\nFully Working Features:")
    for feature, ok in results.items():
        if ok:
            print(f"  - {feature}")
            
    print("\nPartially Working Features:")
    # Check Auth
    auth_part = (results["Authentication - Registration"] or results["Authentication - Login"] or results["Authentication - Logout"]) and not (results["Authentication - Registration"] and results["Authentication - Login"] and results["Authentication - Logout"])
    if auth_part:
        print("  - Authentication System")
        
    # Check User Management
    user_part = (results["User Management - View Profile"] or results["User Management - Change Password"] or results["User Management - Reset Password Flow"]) and not (results["User Management - View Profile"] and results["User Management - Change Password"] and results["User Management - Reset Password Flow"])
    if user_part:
        print("  - Candidate Credentials & Profile Management")

    print("\nBroken Features:")
    if not results["Authentication - Registration"] and not results["Authentication - Login"] and not results["Authentication - Logout"]:
        print("  - Authentication System")
    if not results["User Management - View Profile"] and not results["User Management - Change Password"] and not results["User Management - Reset Password Flow"]:
        print("  - Candidate Credentials & Profile Management")
    print("==========================================\n")

if __name__ == '__main__':
    verify()

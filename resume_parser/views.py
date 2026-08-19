from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Resume
from .parser import parse_pdf
from interviews.services import GeminiService

@login_required
def upload_resume_view(request):
    if request.method == 'POST' and request.FILES.get('resume_file'):
        uploaded_file = request.FILES['resume_file']
        
        if not uploaded_file.name.endswith('.pdf'):
            messages.error(request, "Only PDF files are supported.")
            return render(request, 'resume_parser/upload.html')
            
        try:
            resume_instance = Resume(user=request.user, resume_file=uploaded_file)
            resume_instance.save()
            
            parsed_text = parse_pdf(resume_instance.resume_file.path)
            
            if not parsed_text:
                messages.warning(request, "Could not extract text from the PDF. The file might be scanned or empty. Running with default mock skills.")
            
            ai_data = GeminiService.extract_skills_from_resume(parsed_text)
            resume_instance.parsed_text = parsed_text
            resume_instance.extracted_skills = ai_data.get('skills', '')
            resume_instance.save()
            
            messages.success(request, "Resume parsed and skills analyzed successfully!")
            
            return redirect('select_role')
            
        except Exception as e:
            messages.error(request, f"An error occurred while uploading/parsing: {str(e)}")
            return render(request, 'resume_parser/upload.html')
            
    latest_resume = Resume.objects.filter(user=request.user).order_by('-uploaded_at').first()
    skills_list = []
    if latest_resume and latest_resume.extracted_skills:
        skills_list = [s.strip() for s in latest_resume.extracted_skills.split(',') if s.strip()]
        
    context = {
        'latest_resume': latest_resume,
        'skills_list': skills_list,
        'ai_key_configured': GeminiService.is_configured(),
    }
    return render(request, 'resume_parser/upload.html', context)

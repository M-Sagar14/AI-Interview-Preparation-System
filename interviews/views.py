from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import JobRole, Interview, Question, Answer, InterviewEvaluation
from resume_parser.models import Resume
from .services import GeminiService

@login_required
def select_role_view(request):
    roles = JobRole.objects.all()
    has_resume = Resume.objects.filter(user=request.user).exists()
    
    if request.method == 'POST':
        role_id = request.POST.get('role_id')
        mode = request.POST.get('mode')
        
        if not role_id or not mode:
            messages.error(request, "Please select both a job role and an interview mode.")
            return redirect('select_role')
            
        role = get_object_or_404(JobRole, id=role_id)
        
        interview = Interview.objects.create(
            user=request.user,
            job_role=role,
            mode=mode,
            status='pending',
            created_at=timezone.now()
        )
        
        latest_resume = Resume.objects.filter(user=request.user).order_by('-uploaded_at').first()
        resume_skills = latest_resume.extracted_skills if latest_resume else ""
        
        questions_data = GeminiService.generate_questions(
            resume_skills=resume_skills,
            job_role_title=role.title,
            mode=mode,
            num_questions=5
        )
        
        for q_data in questions_data:
            Question.objects.create(
                interview=interview,
                question_text=q_data.get('question_text', ''),
                category=q_data.get('category', mode),
                difficulty=q_data.get('difficulty', 'medium')
            )
            
        return redirect('interview_session', interview_id=interview.id)
        
    context = {
        'roles': roles,
        'has_resume': has_resume,
    }
    return render(request, 'interviews/select_role.html', context)


@login_required
def interview_session_view(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id, user=request.user)
    
    if interview.status == 'completed':
        messages.info(request, "This interview session has already been completed.")
        return redirect('interview_report', interview_id=interview.id)
        
    questions = interview.questions.all()
    if not questions.exists():
        messages.error(request, "No questions found for this interview. Please start a new session.")
        return redirect('select_role')
        
    if request.method == 'POST':
        start_time = interview.created_at
        end_time = timezone.now()
        duration_seconds = int((end_time - start_time).total_seconds())

        qa_eval_list = []
        for q in questions:
            ans_text = request.POST.get(f'answer_q{q.id}', '').strip()
            

            answer_obj, created = Answer.objects.update_or_create(
                question=q,
                defaults={'answer_text': ans_text}
            )
            
            qa_eval_list.append({
                "question_id": q.id,
                "question_text": q.question_text,
                "answer_text": ans_text
            })
            

        evaluation_data = GeminiService.evaluate_answers(
            questions_and_answers_list=qa_eval_list,
            job_role_title=interview.job_role.title,
            mode=interview.mode
        )
    
        InterviewEvaluation.objects.create(
            interview=interview,
            overall_score=evaluation_data.get('overall_score', 0),
            strengths=evaluation_data.get('strengths', ''),
            weaknesses=evaluation_data.get('weaknesses', ''),
            suggestions=evaluation_data.get('suggestions', '')
        )
        
        ans_eval_dict = {item['question_text'].strip(): item for item in evaluation_data.get('answers_evaluation', [])}
        
        for q in questions:
            q_text = q.question_text.strip()
            eval_item = ans_eval_dict.get(q_text)
            
            if not eval_item:
            
                for item in evaluation_data.get('answers_evaluation', []):
                    if item.get('question_text', '').strip() in q_text or q_text in item.get('question_text', '').strip():
                        eval_item = item
                        break
                        
            if eval_item:
                Answer.objects.filter(question=q).update(
                    evaluation_score=eval_item.get('score', 0),
                    evaluation_feedback=eval_item.get('candidate_evaluation', ''), # Use candidate_evaluation as legacy feedback fallback
                    correct_answer=eval_item.get('correct_answer', ''),
                    explanation=eval_item.get('explanation', ''),
                    candidate_evaluation=eval_item.get('candidate_evaluation', ''),
                    improvement_suggestion=eval_item.get('improvement_suggestion', '')
                )
                

        interview.status = 'completed'
        interview.duration_seconds = duration_seconds
        interview.completed_at = end_time
        interview.save()
        
        messages.success(request, "Interview submitted and evaluated successfully!")
        return redirect('interview_report', interview_id=interview.id)
        
    context = {
        'interview': interview,
        'questions': questions,
        'timer_seconds': 600,
    }
    return render(request, 'interviews/session.html', context)


@login_required
def interview_report_view(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id, user=request.user)
    
    if interview.status != 'completed':
        messages.warning(request, "This interview is not completed yet.")
        return redirect('interview_session', interview_id=interview.id)
        
    evaluation = get_object_or_404(InterviewEvaluation, interview=interview)
    questions = interview.questions.all().select_related('answer')

    mins = interview.duration_seconds // 60
    secs = interview.duration_seconds % 60
    duration_str = f"{mins}m {secs}s"
    
    context = {
        'interview': interview,
        'evaluation': evaluation,
        'questions': questions,
        'duration_str': duration_str,
    }
    return render(request, 'interviews/report.html', context)

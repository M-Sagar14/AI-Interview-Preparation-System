import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import HttpResponse
from interviews.models import Interview, InterviewEvaluation, Question, Answer
from resume_parser.models import Resume


from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'dashboard/home.html')


@login_required
def dashboard_view(request):
    completed_interviews = Interview.objects.filter(user=request.user, status='completed').order_by('-completed_at')
    
    total_interviews = completed_interviews.count()
    
  
    avg_score_data = InterviewEvaluation.objects.filter(interview__user=request.user).aggregate(Avg('overall_score'))
    avg_score = round(avg_score_data['overall_score__avg'], 1) if avg_score_data['overall_score__avg'] is not None else 0
    
   
    latest_resume = Resume.objects.filter(user=request.user).order_by('-uploaded_at').first()
    
    
    past_evaluations = InterviewEvaluation.objects.filter(interview__user=request.user).order_by('-evaluated_at')[:5]
    suggestions = []
    for eval_obj in past_evaluations:
        if eval_obj.suggestions:
            
            points = [p.strip().replace('- ', '') for p in eval_obj.suggestions.split('\n') if p.strip()]
            suggestions.extend(points[:2]) # take top 2 suggestions from each eval
    
    
    suggestions = list(set(suggestions))[:6]
    
    
    if not suggestions:
        if latest_resume:
            suggestions = [
                "Complete a Technical Interview to evaluate your resume-extracted skills.",
                "Review core backend development algorithms and system architecture concepts.",
                "Practice structural behavioral responses using the STAR method."
            ]
        else:
            suggestions = [
                "Upload your resume to extract key professional skills.",
                "Take a Technical or HR mock interview session to generate initial scores.",
                "Fill in all answers comprehensively during interviews to get detailed feedback."
            ]

    
    history_interviews = completed_interviews.reverse()  # Chronological order
    chart_labels = [f"Attempt #{i+1} ({intv.job_role.title[:12]}...)" for i, intv in enumerate(history_interviews)]
    chart_scores = [intv.evaluation.overall_score for intv in history_interviews if hasattr(intv, 'evaluation')]
    
    
    cat_averages = {}
    for mode in ['technical', 'hr', 'aptitude']:
        cat_avg = InterviewEvaluation.objects.filter(
            interview__user=request.user,
            interview__mode=mode
        ).aggregate(Avg('overall_score'))['overall_score__avg']
        cat_averages[mode] = round(cat_avg, 1) if cat_avg is not None else 0

    context = {
        'total_interviews': total_interviews,
        'avg_score': avg_score,
        'latest_resume': latest_resume,
        'completed_interviews': completed_interviews[:5], # top 5 recent
        'suggestions': suggestions,
        'chart_labels': json.dumps(chart_labels),
        'chart_scores': json.dumps(chart_scores),
        'cat_averages': cat_averages,
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def export_pdf_view(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id, user=request.user)
    evaluation = get_object_or_404(InterviewEvaluation, interview=interview)
    questions = interview.questions.all().select_related('answer')
    
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="interview_report_{interview.id}.pdf"'
    
    
    doc = SimpleDocTemplate(
        response, 
        pagesize=letter, 
        rightMargin=40, 
        leftMargin=40, 
        topMargin=40, 
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=20
    )
    
    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=15,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#334155'),
        leading=14
    )
    
    bold_body_style = ParagraphStyle(
        'DocBoldBody',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    question_style = ParagraphStyle(
        'DocQuestion',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.HexColor('#2563EB'),
        leading=14,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    
    feedback_style = ParagraphStyle(
        'DocFeedback',
        parent=body_style,
        textColor=colors.HexColor('#475569'),
        leftIndent=15,
        spaceAfter=8
    )

    story = []
    
    
    story.append(Paragraph("AI Interview Preparation System", title_style))
    story.append(Paragraph(f"Detailed Feedback & Evaluation Report | Candidate: {request.user.username}", subtitle_style))
    story.append(Spacer(1, 10))
    
    
    duration_mins = interview.duration_seconds // 60
    duration_secs = interview.duration_seconds % 60
    duration_str = f"{duration_mins}m {duration_secs}s"
    
    data = [
        [Paragraph("Job Role:", bold_body_style), Paragraph(interview.job_role.title, body_style),
         Paragraph("Overall Score:", bold_body_style), Paragraph(f"{evaluation.overall_score}/100", bold_body_style)],
        [Paragraph("Interview Mode:", bold_body_style), Paragraph(interview.get_mode_display(), body_style),
         Paragraph("Duration:", bold_body_style), Paragraph(duration_str, body_style)],
        [Paragraph("Completed At:", bold_body_style), Paragraph(interview.completed_at.strftime('%Y-%m-%d %H:%M'), body_style),
         Paragraph("Status:", bold_body_style), Paragraph("Evaluated", body_style)]
    ]
    
    meta_table = Table(data, colWidths=[110, 160, 110, 150])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
    ]))
    
    story.append(meta_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Overall Performance Analysis", h2_style))
    story.append(Spacer(1, 5))
    
    feedback_data = [
        [Paragraph("Key Strengths", bold_body_style)],
        [Paragraph(evaluation.strengths.replace('\n', '<br/>'), body_style)],
        [Spacer(1, 5)],
        [Paragraph("Areas for Improvement", bold_body_style)],
        [Paragraph(evaluation.weaknesses.replace('\n', '<br/>'), body_style)],
        [Spacer(1, 5)],
        [Paragraph("Actionable Suggestions", bold_body_style)],
        [Paragraph(evaluation.suggestions.replace('\n', '<br/>'), body_style)]
    ]
    
    feedback_table = Table(feedback_data, colWidths=[530])
    feedback_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FFFFFF')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    
    story.append(feedback_table)
    story.append(Spacer(1, 15))
    story.append(Paragraph("Question-by-Question Breakdown", h2_style))
    story.append(Spacer(1, 5))
    
    for i, q in enumerate(questions):
        q_label = f"Question {i+1}: {q.question_text}"
        story.append(Paragraph(q_label, question_style))
        ans_text = q.answer.answer_text if hasattr(q, 'answer') and q.answer.answer_text else "[No Answer Provided]"
        story.append(Paragraph("<b>Your Answer:</b>", body_style))
        story.append(Paragraph(ans_text.replace('\n', '<br/>'), body_style))
        story.append(Spacer(1, 4))
        score = q.answer.evaluation_score if hasattr(q, 'answer') and q.answer.evaluation_score is not None else 0
        cand_eval = q.answer.candidate_evaluation if hasattr(q, 'answer') and q.answer.candidate_evaluation else (q.answer.evaluation_feedback if hasattr(q, 'answer') else "No evaluation available.")
        correct_ans = q.answer.correct_answer if hasattr(q, 'answer') and q.answer.correct_answer else ""
        explanation = q.answer.explanation if hasattr(q, 'answer') and q.answer.explanation else ""
        imp_sugg = q.answer.improvement_suggestion if hasattr(q, 'answer') and q.answer.improvement_suggestion else ""
        eval_parts = [f"<b>Score: {score}/100</b>", f"<b>Candidate Evaluation:</b> {cand_eval}"]
        if correct_ans:
            eval_parts.append(f"<b>Correct Answer:</b> {correct_ans}")
        if explanation:
            eval_parts.append(f"<b>Explanation:</b> {explanation}")
        if imp_sugg:
            eval_parts.append(f"<b>Improvement Suggestion:</b> {imp_sugg}")
            
        eval_p = "<br/><br/>".join(eval_parts).replace('\n', '<br/>')
        story.append(Paragraph(eval_p, feedback_style))
        story.append(Spacer(1, 10))
        
    doc.build(story)
    return response

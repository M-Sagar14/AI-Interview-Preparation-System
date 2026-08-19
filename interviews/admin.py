from django.contrib import admin
from .models import JobRole, Interview, Question, Answer, InterviewEvaluation

@admin.register(JobRole)
class JobRoleAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'key_skills')
    search_fields = ('title', 'key_skills')
    list_filter = ('title',)
    ordering = ('title',)


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'job_role', 'mode', 'status', 'duration_seconds', 'created_at', 'get_score')
    search_fields = ('user__username', 'job_role__title')
    list_filter = ('mode', 'status', 'created_at')
    inlines = [QuestionInline]
    ordering = ('-created_at',)

    def get_score(self, obj):
        if hasattr(obj, 'evaluation'):
            return f"{obj.evaluation.overall_score}/100"
        return "N/A"
    get_score.short_description = "Evaluation Score"


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('interview', 'question_text_short', 'category', 'difficulty')
    search_fields = ('question_text', 'interview__user__username', 'interview__job_role__title')
    list_filter = ('category', 'difficulty')
    ordering = ('-id',)

    def question_text_short(self, obj):
        return obj.question_text[:75] + "..." if len(obj.question_text) > 75 else obj.question_text
    question_text_short.short_description = "Question Text"


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('get_user', 'get_question', 'evaluation_score')
    search_fields = ('answer_text', 'question__question_text', 'question__interview__user__username')
    list_filter = ('evaluation_score',)
    ordering = ('-id',)

    def get_user(self, obj):
        return obj.question.interview.user.username
    get_user.short_description = "Candidate"

    def get_question(self, obj):
        return obj.question.question_text[:75] + "..." if len(obj.question.question_text) > 75 else obj.question.question_text
    get_question.short_description = "Question"


@admin.register(InterviewEvaluation)
class InterviewEvaluationAdmin(admin.ModelAdmin):
    list_display = ('interview', 'overall_score', 'evaluated_at')
    search_fields = ('interview__user__username', 'interview__job_role__title')
    list_filter = ('overall_score', 'evaluated_at')
    ordering = ('-evaluated_at',)

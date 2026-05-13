from django.contrib import admin

from .models import AnswerOption, Question, Quiz, QuizAttempt, StudentAnswer


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 2


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    inlines = [QuestionInline]
    list_display = ("title", "course", "lesson", "passing_score", "is_published", "created_at")
    list_filter = ("is_published", "course", "created_at")
    search_fields = ("title", "description", "course__title", "lesson__title")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [AnswerOptionInline]
    list_display = ("quiz", "order", "text")
    list_filter = ("quiz",)
    search_fields = ("text", "quiz__title")


@admin.register(AnswerOption)
class AnswerOptionAdmin(admin.ModelAdmin):
    list_display = ("question", "text", "is_correct")
    list_filter = ("is_correct",)
    search_fields = ("text", "question__text")


class StudentAnswerInline(admin.TabularInline):
    model = StudentAnswer
    extra = 0
    readonly_fields = ("question", "selected_option")
    can_delete = False


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    inlines = [StudentAnswerInline]
    list_display = ("quiz", "student", "score", "passed", "started_at", "completed_at")
    list_filter = ("passed", "quiz", "completed_at")
    search_fields = ("quiz__title", "student__username", "student__email")


@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question", "selected_option")
    search_fields = ("attempt__student__username", "question__text", "selected_option__text")

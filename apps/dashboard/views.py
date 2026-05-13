from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from apps.courses.models import Course, CourseReview
from apps.tests.models import QuizAttempt

from .services import (
    get_admin_analytics,
    get_student_analytics,
    get_student_course_progress,
    get_teacher_analytics,
)


class HomeView(TemplateView):
    template_name = "home.html"


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["admin_courses"] = []
        context["student_courses"] = []
        context["student_quiz_attempts"] = []
        context["student_reviews"] = []
        context["teacher_courses"] = []
        context["teacher_quiz_attempts"] = []
        context["teacher_reviews"] = []

        if user.role == "ADMIN":
            context["admin_courses"] = Course.objects.select_related(
                "category", "teacher"
            ).all()[:6]
            context["analytics"] = get_admin_analytics(user)
        elif user.role == "TEACHER":
            context["teacher_courses"] = Course.objects.select_related(
                "category", "teacher"
            ).filter(teacher=user)[:6]
            context["teacher_quiz_attempts"] = QuizAttempt.objects.select_related(
                "quiz", "quiz__course", "student"
            ).filter(
                quiz__course__teacher=user,
                completed_at__isnull=False,
            )[:8]
            context["teacher_reviews"] = CourseReview.objects.select_related(
                "course", "student"
            ).filter(course__teacher=user)[:6]
            context["analytics"] = get_teacher_analytics(user)
        elif user.role == "STUDENT":
            student_attempts = QuizAttempt.objects.select_related(
                "quiz", "quiz__course"
            ).filter(
                student=user,
                completed_at__isnull=False,
            )
            context["student_quiz_attempts"] = student_attempts[:8]
            context["student_reviews"] = CourseReview.objects.select_related(
                "course"
            ).filter(student=user)[:6]
            context["student_courses"] = get_student_course_progress(user)
            context["analytics"] = get_student_analytics(
                user,
                context["student_courses"],
                student_attempts,
            )

        return context

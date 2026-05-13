from apps.lessons.models import LessonProgress
from apps.tests.models import QuizAttempt

from .models import Enrollment


def calculate_course_completion(student, course):
    """Return course completion data used by UI and certificate generation."""
    is_enrolled = Enrollment.objects.filter(
        student=student,
        course=course,
        is_active=True,
    ).exists()

    published_lessons = course.lessons.filter(is_published=True)
    published_quizzes = course.quizzes.filter(is_published=True)

    lessons_count = published_lessons.count()
    completed_lessons_count = LessonProgress.objects.filter(
        student=student,
        lesson__course=course,
        lesson__is_published=True,
        is_completed=True,
    ).count()

    quizzes_count = published_quizzes.count()
    passed_quizzes_count = 0

    for quiz in published_quizzes:
        if QuizAttempt.objects.filter(
            student=student,
            quiz=quiz,
            passed=True,
            completed_at__isnull=False,
        ).exists():
            passed_quizzes_count += 1

    lessons_completed = lessons_count > 0 and completed_lessons_count == lessons_count
    quizzes_completed = passed_quizzes_count == quizzes_count

    return {
        "is_enrolled": is_enrolled,
        "lessons_count": lessons_count,
        "completed_lessons_count": completed_lessons_count,
        "quizzes_count": quizzes_count,
        "passed_quizzes_count": passed_quizzes_count,
        "lessons_completed": lessons_completed,
        "quizzes_completed": quizzes_completed,
        "is_completed": is_enrolled and lessons_completed and quizzes_completed,
    }

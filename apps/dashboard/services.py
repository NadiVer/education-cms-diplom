from django.contrib.auth import get_user_model
from django.db.models import Avg, Count

from apps.activity.services import get_visible_activities
from apps.courses.models import Category, Course, CourseReview, Enrollment
from apps.courses.services import calculate_course_completion
from apps.lessons.models import Lesson, LessonProgress
from apps.messages.models import Message
from apps.notifications.models import Notification
from apps.tests.models import Quiz, QuizAttempt

User = get_user_model()


def build_chart(labels, data):
    return {
        "labels": list(labels),
        "data": list(data),
    }


def get_admin_analytics(user):
    users_by_role = {
        "Администраторы": User.objects.filter(role="ADMIN").count(),
        "Преподаватели": User.objects.filter(role="TEACHER").count(),
        "Студенты": User.objects.filter(role="STUDENT").count(),
    }
    courses_by_category = Category.objects.annotate(courses_count=Count("courses")).order_by("name")

    return {
        "stats": {
            "users_total": User.objects.count(),
            "students_total": users_by_role["Студенты"],
            "teachers_total": users_by_role["Преподаватели"],
            "courses_total": Course.objects.count(),
            "lessons_total": Lesson.objects.count(),
            "quizzes_total": Quiz.objects.count(),
            "messages_total": Message.objects.count(),
            "notifications_total": Notification.objects.count(),
        },
        "charts": {
            "users_by_role": build_chart(users_by_role.keys(), users_by_role.values()),
            "courses_by_category": build_chart(
                [category.name for category in courses_by_category],
                [category.courses_count for category in courses_by_category],
            ),
        },
        "recent_completed_lessons": LessonProgress.objects.select_related(
            "student", "lesson", "lesson__course"
        ).filter(is_completed=True)[:6],
        "recent_passed_quizzes": QuizAttempt.objects.select_related(
            "quiz", "quiz__course", "student"
        ).filter(passed=True, completed_at__isnull=False)[:6],
        "recent_activities": get_visible_activities(user)[:8],
    }


def get_teacher_analytics(teacher):
    courses = Course.objects.filter(teacher=teacher)
    attempts = QuizAttempt.objects.filter(
        quiz__course__teacher=teacher,
        completed_at__isnull=False,
    )
    reviews = CourseReview.objects.filter(course__teacher=teacher)
    completed_courses_count = 0

    for enrollment in Enrollment.objects.select_related("student", "course").filter(
        course__teacher=teacher,
        is_active=True,
    ):
        if calculate_course_completion(enrollment.student, enrollment.course)["is_completed"]:
            completed_courses_count += 1

    scores_by_quiz = (
        attempts.values("quiz__title")
        .annotate(avg_score=Avg("score"))
        .order_by("quiz__title")
    )
    ratings_by_course = (
        reviews.values("course__title")
        .annotate(avg_rating=Avg("rating"))
        .order_by("course__title")
    )

    return {
        "stats": {
            "courses_total": courses.count(),
            "students_total": Enrollment.objects.filter(
                course__teacher=teacher,
                is_active=True,
            ).values("student_id").distinct().count(),
            "quizzes_total": Quiz.objects.filter(course__teacher=teacher).count(),
            "average_score": round(attempts.aggregate(value=Avg("score"))["value"] or 0, 1),
            "average_rating": round(reviews.aggregate(value=Avg("rating"))["value"] or 0, 1),
            "completed_courses_total": completed_courses_count,
        },
        "charts": {
            "average_scores_by_quiz": build_chart(
                [item["quiz__title"] for item in scores_by_quiz],
                [round(item["avg_score"] or 0, 1) for item in scores_by_quiz],
            ),
            "course_ratings": build_chart(
                [item["course__title"] for item in ratings_by_course],
                [round(item["avg_rating"] or 0, 1) for item in ratings_by_course],
            ),
        },
        "recent_completed_lessons": LessonProgress.objects.select_related(
            "student", "lesson", "lesson__course"
        ).filter(lesson__course__teacher=teacher, is_completed=True)[:6],
        "recent_passed_quizzes": attempts.filter(passed=True)[:6],
        "recent_activities": get_visible_activities(teacher)[:8],
    }


def get_student_course_progress(student):
    courses = []
    enrollments = (
        Enrollment.objects.select_related("course", "course__teacher", "course__category")
        .filter(student=student, is_active=True, course__is_published=True)
        .order_by("-enrolled_at")
    )

    for enrollment in enrollments:
        course = enrollment.course
        completion = calculate_course_completion(student, course)
        total_lessons = completion["lessons_count"]
        completed_lessons = completion["completed_lessons_count"]
        progress_percent = round(completed_lessons * 100 / total_lessons) if total_lessons else 0
        courses.append(
            {
                "course": course,
                "total_lessons": total_lessons,
                "completed_lessons": completed_lessons,
                "progress_percent": progress_percent,
                "is_completed": completion["is_completed"],
            }
        )

    return courses


def get_student_analytics(student, student_courses, attempts):
    completed_courses = [item for item in student_courses if item["is_completed"]]
    completed_lessons_total = LessonProgress.objects.filter(
        student=student,
        lesson__is_published=True,
        is_completed=True,
    ).count()

    return {
        "stats": {
            "enrolled_courses_total": len(student_courses),
            "completed_courses_total": len(completed_courses),
            "average_score": round(attempts.aggregate(value=Avg("score"))["value"] or 0, 1),
            "certificates_total": len(completed_courses),
            "completed_lessons_total": completed_lessons_total,
        },
        "charts": {
            "progress_by_course": build_chart(
                [item["course"].title for item in student_courses],
                [item["progress_percent"] for item in student_courses],
            ),
            "test_scores": build_chart(
                [attempt.quiz.title for attempt in attempts],
                [attempt.score for attempt in attempts],
            ),
        },
        "recent_completed_lessons": LessonProgress.objects.select_related(
            "lesson", "lesson__course"
        ).filter(student=student, is_completed=True)[:6],
        "recent_passed_quizzes": attempts.filter(passed=True)[:6],
        "recent_activities": get_visible_activities(student)[:8],
    }

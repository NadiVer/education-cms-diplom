from .models import Notification


def create_notification(recipient, title, message, notification_type):
    notification, _ = Notification.objects.get_or_create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
    )
    return notification


def notify_course_teacher_about_enrollment(enrollment):
    create_notification(
        recipient=enrollment.course.teacher,
        title="Новая запись на курс",
        message=f"Студент {enrollment.student} записался на курс \"{enrollment.course.title}\".",
        notification_type=Notification.NotificationType.COURSE_ENROLLMENT,
    )


def notify_students_about_new_lesson(lesson):
    enrollments = lesson.course.enrollments.select_related("student").filter(is_active=True)
    for enrollment in enrollments:
        create_notification(
            recipient=enrollment.student,
            title="Новый урок",
            message=f"В курсе \"{lesson.course.title}\" опубликован урок \"{lesson.title}\".",
            notification_type=Notification.NotificationType.NEW_LESSON,
        )


def notify_students_about_new_quiz(quiz):
    enrollments = quiz.course.enrollments.select_related("student").filter(is_active=True)
    for enrollment in enrollments:
        create_notification(
            recipient=enrollment.student,
            title="Новый тест",
            message=f"В курсе \"{quiz.course.title}\" опубликован тест \"{quiz.title}\".",
            notification_type=Notification.NotificationType.NEW_QUIZ,
        )


def notify_teacher_about_completed_quiz(attempt):
    create_notification(
        recipient=attempt.quiz.course.teacher,
        title="Студент завершил тест",
        message=(
            f"Студент {attempt.student} завершил тест \"{attempt.quiz.title}\" "
            f"с результатом {attempt.score}%."
        ),
        notification_type=Notification.NotificationType.QUIZ_COMPLETED,
    )

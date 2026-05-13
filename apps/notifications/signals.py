from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.courses.models import Enrollment
from apps.lessons.models import Lesson
from apps.tests.models import Quiz, QuizAttempt

from .services import (
    notify_course_teacher_about_enrollment,
    notify_students_about_new_lesson,
    notify_students_about_new_quiz,
    notify_teacher_about_completed_quiz,
)


@receiver(post_save, sender=Enrollment)
def enrollment_created(sender, instance, created, **kwargs):
    if created and instance.is_active:
        notify_course_teacher_about_enrollment(instance)


@receiver(post_save, sender=Lesson)
def published_lesson_created(sender, instance, created, **kwargs):
    if created and instance.is_published:
        notify_students_about_new_lesson(instance)


@receiver(post_save, sender=Quiz)
def published_quiz_created(sender, instance, created, **kwargs):
    if created and instance.is_published:
        notify_students_about_new_quiz(instance)


@receiver(post_save, sender=QuizAttempt)
def quiz_attempt_completed(sender, instance, created, **kwargs):
    if instance.completed_at and not created:
        notify_teacher_about_completed_quiz(instance)

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from apps.courses.models import Course
from apps.lessons.models import Lesson


class Quiz(models.Model):
    title = models.CharField("название", max_length=200)
    course = models.ForeignKey(
        Course,
        verbose_name="курс",
        related_name="quizzes",
        on_delete=models.CASCADE,
    )
    lesson = models.ForeignKey(
        Lesson,
        verbose_name="урок",
        related_name="quizzes",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    description = models.TextField("описание", blank=True)
    passing_score = models.PositiveIntegerField("проходной балл, %", default=70)
    is_published = models.BooleanField("опубликован", default=False)
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "тест"
        verbose_name_plural = "тесты"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tests:detail", kwargs={"pk": self.pk})


class Question(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        verbose_name="тест",
        related_name="questions",
        on_delete=models.CASCADE,
    )
    text = models.TextField("текст вопроса")
    order = models.PositiveIntegerField("порядок", default=1)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "вопрос"
        verbose_name_plural = "вопросы"

    def __str__(self):
        return self.text[:80]


class AnswerOption(models.Model):
    question = models.ForeignKey(
        Question,
        verbose_name="вопрос",
        related_name="answer_options",
        on_delete=models.CASCADE,
    )
    text = models.CharField("текст ответа", max_length=500)
    is_correct = models.BooleanField("правильный", default=False)

    class Meta:
        ordering = ["id"]
        verbose_name = "вариант ответа"
        verbose_name_plural = "варианты ответов"

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        verbose_name="тест",
        related_name="attempts",
        on_delete=models.CASCADE,
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="студент",
        related_name="quiz_attempts",
        on_delete=models.CASCADE,
    )
    score = models.PositiveIntegerField("результат, %", default=0)
    passed = models.BooleanField("пройден", default=False)
    started_at = models.DateTimeField("дата начала", auto_now_add=True)
    completed_at = models.DateTimeField("дата завершения", blank=True, null=True)

    class Meta:
        ordering = ["-completed_at", "-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["quiz", "student"],
                name="unique_student_quiz_attempt",
            )
        ]
        verbose_name = "попытка теста"
        verbose_name_plural = "попытки тестов"

    def __str__(self):
        return f"{self.student} - {self.quiz} ({self.score}%)"

    def clean(self):
        if QuizAttempt.objects.filter(
            quiz=self.quiz,
            student=self.student,
        ).exclude(pk=self.pk).exists():
            raise ValidationError("Студент уже проходил этот тест.")

    def complete(self, score):
        self.score = score
        self.passed = score >= self.quiz.passing_score
        self.completed_at = timezone.now()
        self.save(update_fields=["score", "passed", "completed_at"])


class StudentAnswer(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt,
        verbose_name="попытка",
        related_name="student_answers",
        on_delete=models.CASCADE,
    )
    question = models.ForeignKey(
        Question,
        verbose_name="вопрос",
        related_name="student_answers",
        on_delete=models.CASCADE,
    )
    selected_option = models.ForeignKey(
        AnswerOption,
        verbose_name="выбранный ответ",
        related_name="student_answers",
        on_delete=models.CASCADE,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_answer_per_question_in_attempt",
            )
        ]
        verbose_name = "ответ студента"
        verbose_name_plural = "ответы студентов"

    def __str__(self):
        return f"{self.attempt} - {self.question}"

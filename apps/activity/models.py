from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    class ActionType(models.TextChoices):
        COURSE_ENROLLED = "COURSE_ENROLLED", "Запись на курс"
        LESSON_COMPLETED = "LESSON_COMPLETED", "Урок завершён"
        QUIZ_PASSED = "QUIZ_PASSED", "Тест пройден"
        QUIZ_FAILED = "QUIZ_FAILED", "Тест не пройден"
        MESSAGE_SENT = "MESSAGE_SENT", "Сообщение отправлено"
        REVIEW_ADDED = "REVIEW_ADDED", "Отзыв добавлен"
        CERTIFICATE_EARNED = "CERTIFICATE_EARNED", "Сертификат получен"
        COURSE_CREATED = "COURSE_CREATED", "Курс создан"
        LESSON_CREATED = "LESSON_CREATED", "Урок создан"
        QUIZ_CREATED = "QUIZ_CREATED", "Тест создан"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="пользователь",
        related_name="activity_logs",
        on_delete=models.CASCADE,
    )
    action_type = models.CharField(
        "тип действия",
        max_length=30,
        choices=ActionType.choices,
    )
    description = models.TextField("описание")
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "запись активности"
        verbose_name_plural = "журнал активности"

    def __str__(self):
        return f"{self.user} - {self.get_action_type_display()}"

    @property
    def badge_class(self):
        return {
            self.ActionType.COURSE_ENROLLED: "text-bg-primary",
            self.ActionType.LESSON_COMPLETED: "text-bg-success",
            self.ActionType.QUIZ_PASSED: "text-bg-success",
            self.ActionType.QUIZ_FAILED: "text-bg-warning",
            self.ActionType.MESSAGE_SENT: "text-bg-info",
            self.ActionType.REVIEW_ADDED: "text-bg-warning",
            self.ActionType.CERTIFICATE_EARNED: "text-bg-success",
            self.ActionType.COURSE_CREATED: "text-bg-primary",
            self.ActionType.LESSON_CREATED: "text-bg-primary",
            self.ActionType.QUIZ_CREATED: "text-bg-primary",
        }.get(self.action_type, "text-bg-secondary")

    @property
    def icon_class(self):
        return {
            self.ActionType.COURSE_ENROLLED: "bi-journal-plus",
            self.ActionType.LESSON_COMPLETED: "bi-check2-circle",
            self.ActionType.QUIZ_PASSED: "bi-ui-checks-grid",
            self.ActionType.QUIZ_FAILED: "bi-ui-checks-grid",
            self.ActionType.MESSAGE_SENT: "bi-envelope",
            self.ActionType.REVIEW_ADDED: "bi-star",
            self.ActionType.CERTIFICATE_EARNED: "bi-award",
            self.ActionType.COURSE_CREATED: "bi-journal-bookmark",
            self.ActionType.LESSON_CREATED: "bi-play-btn",
            self.ActionType.QUIZ_CREATED: "bi-patch-question",
        }.get(self.action_type, "bi-activity")

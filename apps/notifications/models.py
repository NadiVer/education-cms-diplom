from django.conf import settings
from django.db import models


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        COURSE_ENROLLMENT = "COURSE_ENROLLMENT", "Запись на курс"
        NEW_LESSON = "NEW_LESSON", "Новый урок"
        NEW_QUIZ = "NEW_QUIZ", "Новый тест"
        QUIZ_COMPLETED = "QUIZ_COMPLETED", "Тест завершен"
        SYSTEM = "SYSTEM", "Системное уведомление"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="получатель",
        related_name="notifications",
        on_delete=models.CASCADE,
    )
    title = models.CharField("заголовок", max_length=200)
    message = models.TextField("сообщение")
    notification_type = models.CharField(
        "тип уведомления",
        max_length=30,
        choices=NotificationType.choices,
        default=NotificationType.SYSTEM,
    )
    is_read = models.BooleanField("прочитано", default=False)
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "уведомление"
        verbose_name_plural = "уведомления"

    def __str__(self):
        return f"{self.recipient} - {self.title}"

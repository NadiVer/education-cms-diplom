from django.conf import settings
from django.db import models

from apps.courses.models import Course


class Message(models.Model):
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="отправитель",
        related_name="sent_messages",
        on_delete=models.CASCADE,
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="получатель",
        related_name="received_messages",
        on_delete=models.CASCADE,
    )
    course = models.ForeignKey(
        Course,
        verbose_name="курс",
        related_name="messages",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    subject = models.CharField("тема", max_length=200)
    body = models.TextField("сообщение")
    is_read = models.BooleanField("прочитано", default=False)
    created_at = models.DateTimeField("дата отправки", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "сообщение"
        verbose_name_plural = "сообщения"

    def __str__(self):
        return self.subject

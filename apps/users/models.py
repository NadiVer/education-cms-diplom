from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Администратор"
        TEACHER = "TEACHER", "Преподаватель"
        STUDENT = "STUDENT", "Студент"

    email = models.EmailField("email", unique=True)
    role = models.CharField(
        "роль",
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    avatar = models.ImageField(
        "аватар",
        upload_to="users/avatars/",
        blank=True,
        null=True,
    )
    bio = models.TextField("о себе", blank=True)
    phone_number = models.CharField("номер телефона", max_length=20, blank=True)
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    REQUIRED_FIELDS = ["email"]

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def __str__(self):
        return self.get_full_name() or self.username

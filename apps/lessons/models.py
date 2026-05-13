from uuid import uuid4

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.courses.models import Course


def build_unique_lesson_slug(course, source_value, instance_pk=None):
    # Slugs are unique inside a course, so teachers can reuse lesson titles elsewhere.
    base_slug = slugify(source_value) or f"lesson-{uuid4().hex[:8]}"
    slug = base_slug
    counter = 1
    queryset = Lesson.objects.filter(course=course)

    if instance_pk:
        queryset = queryset.exclude(pk=instance_pk)

    while queryset.filter(slug=slug).exists():
        counter += 1
        slug = f"{base_slug}-{counter}"

    return slug


class Lesson(models.Model):
    course = models.ForeignKey(
        Course,
        verbose_name="курс",
        related_name="lessons",
        on_delete=models.CASCADE,
    )
    title = models.CharField("название", max_length=200)
    slug = models.SlugField("slug", max_length=220, blank=True)
    content = models.TextField("содержание")
    video_url = models.URLField("ссылка на видео", blank=True)
    order = models.PositiveIntegerField("порядок", default=1)
    is_published = models.BooleanField("опубликован", default=False)
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    class Meta:
        ordering = ["order", "created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "slug"],
                name="unique_lesson_slug_per_course",
            ),
            models.UniqueConstraint(
                fields=["course", "order"],
                name="unique_lesson_order_per_course",
            ),
        ]
        verbose_name = "урок"
        verbose_name_plural = "уроки"

    def __str__(self):
        return f"{self.course.title}: {self.title}"

    def get_absolute_url(self):
        return reverse(
            "lessons:detail",
            kwargs={"course_slug": self.course.slug, "slug": self.slug},
        )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_lesson_slug(self.course, self.title, self.pk)
        super().save(*args, **kwargs)


class LessonMaterial(models.Model):
    class MaterialType(models.TextChoices):
        FILE = "FILE", "Файл"
        LINK = "LINK", "Ссылка"
        VIDEO = "VIDEO", "Видео"
        IMAGE = "IMAGE", "Изображение"

    lesson = models.ForeignKey(
        Lesson,
        verbose_name="урок",
        related_name="materials",
        on_delete=models.CASCADE,
    )
    title = models.CharField("название", max_length=200)
    material_type = models.CharField(
        "тип материала",
        max_length=10,
        choices=MaterialType.choices,
        default=MaterialType.FILE,
    )
    file = models.FileField(
        "файл",
        upload_to="lessons/materials/",
        blank=True,
        null=True,
    )
    url = models.URLField("ссылка", blank=True)
    description = models.TextField("описание", blank=True)
    uploaded_at = models.DateTimeField("дата загрузки", auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "материал урока"
        verbose_name_plural = "материалы уроков"

    def __str__(self):
        return self.title


class LessonProgress(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="студент",
        related_name="lesson_progress",
        on_delete=models.CASCADE,
    )
    lesson = models.ForeignKey(
        Lesson,
        verbose_name="урок",
        related_name="progress_records",
        on_delete=models.CASCADE,
    )
    is_completed = models.BooleanField("пройден", default=False)
    completed_at = models.DateTimeField("дата прохождения", blank=True, null=True)

    class Meta:
        ordering = ["-completed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "lesson"],
                name="unique_student_lesson_progress",
            )
        ]
        verbose_name = "прогресс урока"
        verbose_name_plural = "прогресс уроков"

    def __str__(self):
        return f"{self.student} - {self.lesson}"

    def save(self, *args, **kwargs):
        if self.is_completed and not self.completed_at:
            self.completed_at = timezone.now()
        if not self.is_completed:
            self.completed_at = None
        super().save(*args, **kwargs)

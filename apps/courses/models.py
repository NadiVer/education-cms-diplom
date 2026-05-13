from uuid import uuid4

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def build_unique_slug(instance, source_value):
    # Admin users can leave slug empty; this keeps URLs stable and unique.
    base_slug = slugify(source_value) or f"{instance._meta.model_name}-{uuid4().hex[:8]}"
    slug = base_slug
    counter = 1
    queryset = instance.__class__.objects.all()

    while queryset.filter(slug=slug).exclude(pk=instance.pk).exists():
        counter += 1
        slug = f"{base_slug}-{counter}"

    return slug


class Category(models.Model):
    name = models.CharField("название", max_length=150)
    slug = models.SlugField("slug", max_length=170, unique=True, blank=True)
    description = models.TextField("описание", blank=True)
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "категория"
        verbose_name_plural = "категории"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_slug(self, self.name)
        super().save(*args, **kwargs)


class Course(models.Model):
    title = models.CharField("название", max_length=200)
    slug = models.SlugField("slug", max_length=220, unique=True, blank=True)
    description = models.TextField("описание")
    category = models.ForeignKey(
        Category,
        verbose_name="категория",
        related_name="courses",
        on_delete=models.PROTECT,
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="преподаватель",
        related_name="teaching_courses",
        on_delete=models.PROTECT,
    )
    cover_image = models.ImageField(
        "обложка",
        upload_to="courses/covers/",
        blank=True,
        null=True,
    )
    is_published = models.BooleanField("опубликован", default=False)
    created_at = models.DateTimeField("дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("дата обновления", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "курс"
        verbose_name_plural = "курсы"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("courses:detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_slug(self, self.title)
        super().save(*args, **kwargs)


class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="студент",
        related_name="course_enrollments",
        on_delete=models.CASCADE,
    )
    course = models.ForeignKey(
        Course,
        verbose_name="курс",
        related_name="enrollments",
        on_delete=models.CASCADE,
    )
    enrolled_at = models.DateTimeField("дата записи", auto_now_add=True)
    is_active = models.BooleanField("активна", default=True)

    class Meta:
        ordering = ["-enrolled_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "course"],
                name="unique_student_course_enrollment",
            )
        ]
        verbose_name = "запись на курс"
        verbose_name_plural = "записи на курсы"

    def __str__(self):
        return f"{self.student} - {self.course}"


class CourseReview(models.Model):
    course = models.ForeignKey(
        Course,
        verbose_name="курс",
        related_name="reviews",
        on_delete=models.CASCADE,
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="студент",
        related_name="course_reviews",
        on_delete=models.CASCADE,
    )
    rating = models.PositiveSmallIntegerField(
        "оценка",
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField("комментарий")
    created_at = models.DateTimeField("дата создания", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "student"],
                name="unique_student_course_review",
            )
        ]
        verbose_name = "отзыв о курсе"
        verbose_name_plural = "отзывы о курсах"

    def __str__(self):
        return f"{self.course} - {self.student} ({self.rating})"

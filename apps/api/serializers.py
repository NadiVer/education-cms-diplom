from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.courses.models import Category, Course
from apps.lessons.models import Lesson
from apps.notifications.models import Notification
from apps.tests.models import Quiz, QuizAttempt

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Текущий пользователь и его роль в системе."""

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "avatar",
            "bio",
            "phone_number",
            "created_at",
        )
        read_only_fields = fields


class CategorySerializer(serializers.ModelSerializer):
    """Категория образовательных курсов."""

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "created_at")
        read_only_fields = ("created_at",)


class CourseSerializer(serializers.ModelSerializer):
    """Курс с категорией, преподавателем и статусом публикации."""

    category_detail = CategorySerializer(source="category", read_only=True)
    teacher_detail = UserSerializer(source="teacher", read_only=True)

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "slug",
            "description",
            "category",
            "category_detail",
            "teacher",
            "teacher_detail",
            "cover_image",
            "is_published",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("teacher", "created_at", "updated_at")


class LessonSerializer(serializers.ModelSerializer):
    """Урок курса, доступный по правилам роли пользователя."""

    course_detail = CourseSerializer(source="course", read_only=True)

    class Meta:
        model = Lesson
        fields = (
            "id",
            "course",
            "course_detail",
            "title",
            "slug",
            "content",
            "video_url",
            "order",
            "is_published",
            "created_at",
        )
        read_only_fields = ("created_at",)

    def validate_course(self, course):
        request = self.context.get("request")
        if request and request.user.is_authenticated and request.user.role == "TEACHER":
            if course.teacher_id != request.user.id:
                raise serializers.ValidationError("Можно управлять уроками только своих курсов.")
        return course


class QuizSerializer(serializers.ModelSerializer):
    """Тест, связанный с курсом и опционально с уроком."""

    course_detail = CourseSerializer(source="course", read_only=True)
    lesson_detail = LessonSerializer(source="lesson", read_only=True)

    class Meta:
        model = Quiz
        fields = (
            "id",
            "title",
            "course",
            "course_detail",
            "lesson",
            "lesson_detail",
            "description",
            "passing_score",
            "is_published",
            "created_at",
        )
        read_only_fields = ("created_at",)

    def validate(self, attrs):
        request = self.context.get("request")
        course = attrs.get("course") or getattr(self.instance, "course", None)
        lesson = attrs.get("lesson") or getattr(self.instance, "lesson", None)

        if lesson and course and lesson.course_id != course.id:
            raise serializers.ValidationError("Урок должен относиться к выбранному курсу.")

        if request and request.user.is_authenticated and request.user.role == "TEACHER":
            if course and course.teacher_id != request.user.id:
                raise serializers.ValidationError("Можно управлять тестами только своих курсов.")

        return attrs


class QuizAttemptSerializer(serializers.ModelSerializer):
    """Попытка прохождения теста текущим студентом."""

    quiz_detail = QuizSerializer(source="quiz", read_only=True)

    class Meta:
        model = QuizAttempt
        fields = (
            "id",
            "quiz",
            "quiz_detail",
            "student",
            "score",
            "passed",
            "started_at",
            "completed_at",
        )
        read_only_fields = ("student", "score", "passed", "started_at", "completed_at")

    def validate_quiz(self, quiz):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Требуется авторизация.")

        user = request.user
        if user.role != "STUDENT":
            raise serializers.ValidationError("Проходить тест может только студент.")
        if not quiz.is_published or not quiz.course.is_published:
            raise serializers.ValidationError("Тест недоступен для прохождения.")
        if not quiz.course.enrollments.filter(student=user, is_active=True).exists():
            raise serializers.ValidationError("Студент не записан на курс.")
        if QuizAttempt.objects.filter(quiz=quiz, student=user).exists():
            raise serializers.ValidationError("Повторное прохождение теста недоступно.")
        return quiz


class NotificationSerializer(serializers.ModelSerializer):
    """Уведомление текущего пользователя."""

    class Meta:
        model = Notification
        fields = (
            "id",
            "recipient",
            "title",
            "message",
            "notification_type",
            "is_read",
            "created_at",
        )
        read_only_fields = ("recipient", "created_at")

from django.db.models import Q
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, permissions, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.activity.models import ActivityLog
from apps.activity.services import create_activity
from apps.courses.models import Category, Course, Enrollment
from apps.lessons.models import Lesson
from apps.notifications.models import Notification
from apps.tests.models import Quiz, QuizAttempt

from .permissions import IsAdminTeacherOrReadOnlyPublished, IsNotificationOwner
from .serializers import (
    CategorySerializer,
    CourseSerializer,
    LessonSerializer,
    NotificationSerializer,
    QuizAttemptSerializer,
    QuizSerializer,
    UserSerializer,
)


@extend_schema(
    summary="Текущий пользователь",
    description="Возвращает профиль пользователя, авторизованного через Django session.",
    responses=UserSerializer,
)
class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get(self, request):
        serializer = self.serializer_class(request.user, context={"request": request})
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(summary="Список категорий", description="Публичный список категорий курсов."),
    retrieve=extend_schema(summary="Категория", description="Детальная информация о категории."),
)
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    search_fields = ("name",)
    ordering_fields = ("created_at", "name")


@extend_schema_view(
    list=extend_schema(
        summary="Список курсов",
        description="Анонимные и студенты видят опубликованные курсы; преподаватель видит свои; администратор видит все.",
    ),
    retrieve=extend_schema(summary="Курс", description="Детальная информация о курсе."),
    create=extend_schema(summary="Создать курс", description="Доступно ADMIN и TEACHER."),
    update=extend_schema(summary="Обновить курс", description="TEACHER может обновлять только свои курсы."),
    partial_update=extend_schema(summary="Частично обновить курс"),
    destroy=extend_schema(summary="Удалить курс", description="TEACHER может удалять только свои курсы."),
)
class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    permission_classes = [IsAdminTeacherOrReadOnlyPublished]
    search_fields = ("title",)
    ordering_fields = ("created_at", "title")

    def get_queryset(self):
        queryset = Course.objects.select_related("category", "teacher")
        category = self.request.query_params.get("category")

        if category:
            category_filter = Q(category__slug=category)
            if category.isdigit():
                category_filter |= Q(category_id=int(category))
            queryset = queryset.filter(category_filter)

        user = self.request.user
        if not user.is_authenticated or user.role == "STUDENT":
            return queryset.filter(is_published=True)
        if user.role == "TEACHER":
            return queryset.filter(teacher=user)
        return queryset

    def perform_create(self, serializer):
        course = serializer.save(teacher=self.request.user)
        create_activity(
            self.request.user,
            ActivityLog.ActionType.COURSE_CREATED,
            f"Создан курс «{course.title}».",
        )


@extend_schema_view(
    list=extend_schema(
        summary="Список уроков",
        description="Студент видит уроки только курсов, на которые записан; анонимный пользователь видит опубликованные уроки.",
    ),
    retrieve=extend_schema(summary="Урок", description="Детальная информация об уроке."),
    create=extend_schema(summary="Создать урок", description="Доступно ADMIN и TEACHER для своих курсов."),
    update=extend_schema(summary="Обновить урок"),
    partial_update=extend_schema(summary="Частично обновить урок"),
    destroy=extend_schema(summary="Удалить урок"),
)
class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer
    permission_classes = [IsAdminTeacherOrReadOnlyPublished]
    search_fields = ("title",)
    ordering_fields = ("created_at", "title")

    def get_queryset(self):
        queryset = Lesson.objects.select_related("course", "course__teacher")
        user = self.request.user

        if not user.is_authenticated:
            return queryset.filter(is_published=True, course__is_published=True)
        if user.role == "ADMIN":
            return queryset
        if user.role == "TEACHER":
            return queryset.filter(course__teacher=user)
        if user.role == "STUDENT":
            return queryset.filter(
                is_published=True,
                course__is_published=True,
                course__enrollments__student=user,
                course__enrollments__is_active=True,
            ).distinct()
        return queryset.none()

    def perform_create(self, serializer):
        lesson = serializer.save()
        create_activity(
            self.request.user,
            ActivityLog.ActionType.LESSON_CREATED,
            f"Создан урок «{lesson.title}» в курсе «{lesson.course.title}».",
        )


@extend_schema_view(
    list=extend_schema(
        summary="Список тестов",
        description="Студент видит опубликованные тесты доступных курсов; преподаватель видит тесты своих курсов.",
    ),
    retrieve=extend_schema(summary="Тест", description="Детальная информация о тесте."),
    create=extend_schema(summary="Создать тест", description="Доступно ADMIN и TEACHER для своих курсов."),
    update=extend_schema(summary="Обновить тест"),
    partial_update=extend_schema(summary="Частично обновить тест"),
    destroy=extend_schema(summary="Удалить тест"),
)
class QuizViewSet(viewsets.ModelViewSet):
    serializer_class = QuizSerializer
    permission_classes = [IsAdminTeacherOrReadOnlyPublished]
    search_fields = ("title",)
    ordering_fields = ("created_at", "title")

    def get_queryset(self):
        queryset = Quiz.objects.select_related("course", "lesson", "course__teacher")
        user = self.request.user

        if not user.is_authenticated:
            return queryset.filter(is_published=True, course__is_published=True)
        if user.role == "ADMIN":
            return queryset
        if user.role == "TEACHER":
            return queryset.filter(course__teacher=user)
        if user.role == "STUDENT":
            enrolled_courses = Enrollment.objects.filter(
                student=user,
                is_active=True,
            ).values("course_id")
            return queryset.filter(
                is_published=True,
                course__is_published=True,
                course_id__in=enrolled_courses,
            )
        return queryset.none()

    def perform_create(self, serializer):
        quiz = serializer.save()
        create_activity(
            self.request.user,
            ActivityLog.ActionType.QUIZ_CREATED,
            f"Создан тест «{quiz.title}» в курсе «{quiz.course.title}».",
        )


@extend_schema_view(
    list=extend_schema(summary="Мои попытки тестов", description="Студент видит свои попытки, преподаватель - попытки по своим курсам, администратор - все."),
    retrieve=extend_schema(summary="Попытка теста", description="Детальная информация о попытке теста."),
    create=extend_schema(summary="Создать попытку", description="Студент может создать только одну попытку на один тест."),
)
class QuizAttemptViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = QuizAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]
    ordering_fields = ("started_at", "completed_at", "score")

    def get_queryset(self):
        queryset = QuizAttempt.objects.select_related("quiz", "quiz__course", "student")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        if user.role == "TEACHER":
            return queryset.filter(quiz__course__teacher=user)
        return queryset.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


@extend_schema_view(
    list=extend_schema(summary="Мои уведомления", description="Возвращает только уведомления текущего пользователя."),
    retrieve=extend_schema(summary="Уведомление", description="Детальная информация о своём уведомлении."),
    create=extend_schema(summary="Создать уведомление", description="Получателем всегда становится текущий пользователь."),
    update=extend_schema(summary="Обновить уведомление"),
    partial_update=extend_schema(summary="Частично обновить уведомление"),
    destroy=extend_schema(summary="Удалить уведомление"),
)
class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsNotificationOwner]
    ordering_fields = ("created_at", "title")

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Notification.objects.none()
        return Notification.objects.filter(recipient=self.request.user)

    def perform_create(self, serializer):
        serializer.save(recipient=self.request.user)

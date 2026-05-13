from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    CourseViewSet,
    LessonViewSet,
    NotificationViewSet,
    QuizAttemptViewSet,
    QuizViewSet,
    CurrentUserView,
)

app_name = "api"

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("courses", CourseViewSet, basename="course")
router.register("lessons", LessonViewSet, basename="lesson")
router.register("tests", QuizViewSet, basename="test")
router.register("quiz-attempts", QuizAttemptViewSet, basename="quiz-attempt")
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path("users/me/", CurrentUserView.as_view(), name="current_user"),
]

urlpatterns += router.urls

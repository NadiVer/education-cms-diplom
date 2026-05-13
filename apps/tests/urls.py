from django.urls import path

from .views import (
    AnswerOptionCreateView,
    AnswerOptionDeleteView,
    AnswerOptionUpdateView,
    QuestionCreateView,
    QuestionDeleteView,
    QuestionUpdateView,
    QuizCreateView,
    QuizAttemptDetailView,
    QuizAttemptsCSVExportView,
    QuizAttemptsListView,
    QuizDeleteView,
    QuizDetailView,
    QuizListView,
    QuizResultView,
    QuizTakeView,
    QuizUpdateView,
)

app_name = "tests"

urlpatterns = [
    path("", QuizListView.as_view(), name="list"),
    path("create/", QuizCreateView.as_view(), name="create"),
    path("<int:quiz_id>/questions/create/", QuestionCreateView.as_view(), name="question_create"),
    path("questions/<int:pk>/edit/", QuestionUpdateView.as_view(), name="question_update"),
    path("questions/<int:pk>/delete/", QuestionDeleteView.as_view(), name="question_delete"),
    path(
        "questions/<int:question_id>/answers/create/",
        AnswerOptionCreateView.as_view(),
        name="answer_create",
    ),
    path("answers/<int:pk>/edit/", AnswerOptionUpdateView.as_view(), name="answer_update"),
    path("answers/<int:pk>/delete/", AnswerOptionDeleteView.as_view(), name="answer_delete"),
    path("<int:pk>/", QuizDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", QuizUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", QuizDeleteView.as_view(), name="delete"),
    path("<int:pk>/take/", QuizTakeView.as_view(), name="take"),
    path("<int:quiz_id>/attempts/export/", QuizAttemptsCSVExportView.as_view(), name="attempts_export"),
    path("<int:quiz_id>/attempts/", QuizAttemptsListView.as_view(), name="attempts"),
    path("attempts/<int:pk>/", QuizAttemptDetailView.as_view(), name="attempt_detail"),
    path("attempts/<int:pk>/result/", QuizResultView.as_view(), name="result"),
]

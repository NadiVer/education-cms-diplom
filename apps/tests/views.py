import csv

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Prefetch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DeleteView, DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView

from apps.activity.models import ActivityLog
from apps.activity.services import create_activity
from apps.courses.models import Enrollment

from .forms import AnswerOptionForm, QuestionForm, QuizForm
from .models import AnswerOption, Question, Quiz, QuizAttempt, StudentAnswer


class QuizAccessMixin:
    def user_can_manage_quiz(self, quiz):
        user = self.request.user
        return user.is_authenticated and (
            user.role == "ADMIN" or (user.role == "TEACHER" and quiz.course.teacher_id == user.id)
        )

    def user_can_create_quiz(self):
        user = self.request.user
        return user.is_authenticated and user.role in ("ADMIN", "TEACHER")

    def user_can_take_quiz(self, quiz):
        user = self.request.user
        return (
            user.is_authenticated
            and user.role == "STUDENT"
            and quiz.is_published
            and not QuizAttempt.objects.filter(quiz=quiz, student=user).exists()
            and Enrollment.objects.filter(
                student=user,
                course=quiz.course,
                is_active=True,
            ).exists()
        )

    def get_managed_quiz_queryset(self):
        queryset = Quiz.objects.select_related("course", "course__teacher")
        user = self.request.user
        if user.role == "ADMIN":
            return queryset
        if user.role == "TEACHER":
            return queryset.filter(course__teacher=user)
        return queryset.none()


class QuizManageRequiredMixin(QuizAccessMixin, LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        if hasattr(self, "get_object") and self.kwargs.get("pk"):
            return self.user_can_manage_quiz(self.get_object())
        return self.user_can_create_quiz()


class QuizListView(QuizAccessMixin, ListView):
    model = Quiz
    template_name = "tests/quiz_list.html"
    context_object_name = "quizzes"
    paginate_by = 10

    def get_queryset(self):
        queryset = Quiz.objects.select_related("course", "lesson", "course__teacher")
        user = self.request.user

        if user.is_authenticated and user.role == "ADMIN":
            return queryset
        if user.is_authenticated and user.role == "TEACHER":
            return queryset.filter(course__teacher=user)
        if user.is_authenticated and user.role == "STUDENT":
            return queryset.filter(
                is_published=True,
                course__enrollments__student=user,
                course__enrollments__is_active=True,
            ).distinct()
        return queryset.filter(is_published=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_create_quiz"] = self.user_can_create_quiz()
        return context


class QuizDetailView(QuizAccessMixin, DetailView):
    model = Quiz
    template_name = "tests/quiz_detail.html"
    context_object_name = "quiz"

    def get_queryset(self):
        queryset = Quiz.objects.select_related("course", "lesson", "course__teacher").prefetch_related(
            "questions__answer_options"
        )
        user = self.request.user

        if user.is_authenticated and user.role == "ADMIN":
            return queryset
        if user.is_authenticated and user.role == "TEACHER":
            return queryset.filter(course__teacher=user)
        if user.is_authenticated and user.role == "STUDENT":
            return queryset.filter(
                is_published=True,
                course__enrollments__student=user,
                course__enrollments__is_active=True,
            ).distinct()
        return queryset.filter(is_published=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_manage_quiz"] = self.user_can_manage_quiz(self.object)
        context["can_take_quiz"] = self.user_can_take_quiz(self.object)
        context["latest_attempt"] = None

        if self.request.user.is_authenticated and self.request.user.role == "STUDENT":
            context["latest_attempt"] = self.object.attempts.filter(
                student=self.request.user,
            ).first()

        return context


class QuizChildManageMixin(QuizAccessMixin, LoginRequiredMixin, UserPassesTestMixin):
    def get_success_url(self):
        return self.get_quiz().get_absolute_url()


class QuestionCreateView(QuizChildManageMixin, CreateView):
    model = Question
    form_class = QuestionForm
    template_name = "tests/question_form.html"

    def get_quiz(self):
        if not hasattr(self, "_quiz"):
            self._quiz = get_object_or_404(
                self.get_managed_quiz_queryset(),
                pk=self.kwargs["quiz_id"],
            )
        return self._quiz

    def test_func(self):
        return self.request.user.role in ("ADMIN", "TEACHER") and self.get_quiz()

    def form_valid(self, form):
        form.instance.quiz = self.get_quiz()
        messages.success(self.request, "Вопрос добавлен.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["quiz"] = self.get_quiz()
        return context


class QuestionUpdateView(QuizChildManageMixin, UpdateView):
    model = Question
    form_class = QuestionForm
    template_name = "tests/question_form.html"

    def get_queryset(self):
        return Question.objects.select_related("quiz", "quiz__course").filter(
            quiz__in=self.get_managed_quiz_queryset()
        )

    def get_quiz(self):
        return self.object.quiz

    def test_func(self):
        return self.get_object() is not None

    def form_valid(self, form):
        messages.success(self.request, "Вопрос обновлен.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["quiz"] = self.object.quiz
        return context


class QuestionDeleteView(QuizChildManageMixin, DeleteView):
    model = Question
    template_name = "tests/question_confirm_delete.html"

    def get_queryset(self):
        return Question.objects.select_related("quiz", "quiz__course").filter(
            quiz__in=self.get_managed_quiz_queryset()
        )

    def get_quiz(self):
        return self.object.quiz

    def test_func(self):
        return self.get_object() is not None

    def form_valid(self, form):
        messages.success(self.request, "Вопрос удален.")
        return super().form_valid(form)


class AnswerOptionCreateView(QuizChildManageMixin, CreateView):
    model = AnswerOption
    form_class = AnswerOptionForm
    template_name = "tests/answer_form.html"

    def get_question(self):
        if not hasattr(self, "_question"):
            self._question = get_object_or_404(
                Question.objects.select_related("quiz", "quiz__course").filter(
                    quiz__in=self.get_managed_quiz_queryset()
                ),
                pk=self.kwargs["question_id"],
            )
        return self._question

    def get_quiz(self):
        return self.get_question().quiz

    def test_func(self):
        return self.request.user.role in ("ADMIN", "TEACHER") and self.get_question()

    def form_valid(self, form):
        form.instance.question = self.get_question()
        messages.success(self.request, "Вариант ответа добавлен.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["question"] = self.get_question()
        context["quiz"] = self.get_quiz()
        return context


class AnswerOptionUpdateView(QuizChildManageMixin, UpdateView):
    model = AnswerOption
    form_class = AnswerOptionForm
    template_name = "tests/answer_form.html"

    def get_queryset(self):
        return AnswerOption.objects.select_related(
            "question", "question__quiz", "question__quiz__course"
        ).filter(question__quiz__in=self.get_managed_quiz_queryset())

    def get_quiz(self):
        return self.object.question.quiz

    def test_func(self):
        return self.get_object() is not None

    def form_valid(self, form):
        messages.success(self.request, "Вариант ответа обновлен.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["question"] = self.object.question
        context["quiz"] = self.object.question.quiz
        return context


class AnswerOptionDeleteView(QuizChildManageMixin, DeleteView):
    model = AnswerOption
    template_name = "tests/answer_confirm_delete.html"

    def get_queryset(self):
        return AnswerOption.objects.select_related(
            "question", "question__quiz", "question__quiz__course"
        ).filter(question__quiz__in=self.get_managed_quiz_queryset())

    def get_quiz(self):
        return self.object.question.quiz

    def test_func(self):
        return self.get_object() is not None

    def form_valid(self, form):
        messages.success(self.request, "Вариант ответа удален.")
        return super().form_valid(form)


class QuizCreateView(QuizManageRequiredMixin, CreateView):
    model = Quiz
    form_class = QuizForm
    template_name = "tests/quiz_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Тест создан.")
        response = super().form_valid(form)
        create_activity(
            self.request.user,
            ActivityLog.ActionType.QUIZ_CREATED,
            f"Создан тест «{self.object.title}» в курсе «{self.object.course.title}».",
        )
        return response


class QuizUpdateView(QuizManageRequiredMixin, UpdateView):
    model = Quiz
    form_class = QuizForm
    template_name = "tests/quiz_form.html"

    def get_queryset(self):
        queryset = Quiz.objects.select_related("course", "course__teacher")
        if self.request.user.role == "TEACHER":
            queryset = queryset.filter(course__teacher=self.request.user)
        return queryset

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Тест обновлен.")
        return super().form_valid(form)


class QuizDeleteView(QuizManageRequiredMixin, DeleteView):
    model = Quiz
    template_name = "tests/quiz_confirm_delete.html"
    success_url = reverse_lazy("tests:list")

    def get_queryset(self):
        queryset = Quiz.objects.select_related("course", "course__teacher")
        if self.request.user.role == "TEACHER":
            queryset = queryset.filter(course__teacher=self.request.user)
        return queryset

    def form_valid(self, form):
        messages.success(self.request, "Тест удален.")
        return super().form_valid(form)


class QuizTakeView(QuizAccessMixin, LoginRequiredMixin, UserPassesTestMixin, View):
    template_name = "tests/quiz_take.html"

    def get_quiz(self):
        if not hasattr(self, "_quiz"):
            self._quiz = get_object_or_404(
                Quiz.objects.select_related("course", "lesson").prefetch_related(
                    Prefetch(
                        "questions__answer_options",
                        queryset=AnswerOption.objects.order_by("id"),
                    )
                ),
                pk=self.kwargs["pk"],
            )
        return self._quiz

    def test_func(self):
        quiz = self.get_quiz()
        user = self.request.user
        return (
            user.is_authenticated
            and user.role == "STUDENT"
            and quiz.is_published
            and Enrollment.objects.filter(
                student=user,
                course=quiz.course,
                is_active=True,
            ).exists()
        )

    def get(self, request, pk):
        quiz = self.get_quiz()
        existing_attempt = QuizAttempt.objects.filter(quiz=quiz, student=request.user).first()
        if existing_attempt:
            messages.info(request, "Вы уже проходили этот тест.")
            return redirect("tests:attempt_detail", pk=existing_attempt.pk)
        return render(request, self.template_name, {"quiz": quiz})

    def post(self, request, pk):
        quiz = self.get_quiz()
        existing_attempt = QuizAttempt.objects.filter(quiz=quiz, student=request.user).first()
        if existing_attempt:
            messages.info(request, "Повторное прохождение теста недоступно.")
            return redirect("tests:attempt_detail", pk=existing_attempt.pk)

        questions = list(quiz.questions.prefetch_related("answer_options"))
        total_questions = len(questions)

        if total_questions == 0:
            messages.error(request, "В тесте пока нет вопросов.")
            return redirect(quiz)

        attempt = QuizAttempt.objects.create(quiz=quiz, student=request.user)
        correct_answers = 0

        for question in questions:
            selected_option_id = request.POST.get(f"question_{question.id}")
            selected_option = None

            if selected_option_id:
                selected_option = question.answer_options.filter(pk=selected_option_id).first()

            if selected_option:
                StudentAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_option=selected_option,
                )
                if selected_option.is_correct:
                    correct_answers += 1

        score = round(correct_answers * 100 / total_questions)
        attempt.complete(score)
        action_type = (
            ActivityLog.ActionType.QUIZ_PASSED
            if attempt.passed
            else ActivityLog.ActionType.QUIZ_FAILED
        )
        create_activity(
            request.user,
            action_type,
            f"Завершён тест «{quiz.title}» в курсе «{quiz.course.title}» с результатом {attempt.score}%.",
        )
        return redirect("tests:attempt_detail", pk=attempt.pk)


class QuizResultView(LoginRequiredMixin, DetailView):
    model = QuizAttempt
    template_name = "tests/quiz_attempt_detail.html"
    context_object_name = "attempt"

    def get_queryset(self):
        queryset = QuizAttempt.objects.select_related(
            "quiz", "quiz__course", "student"
        ).prefetch_related(
            "student_answers__question",
            "student_answers__selected_option",
            "student_answers__question__answer_options",
        )
        if self.request.user.role == "ADMIN":
            return queryset
        if self.request.user.role == "TEACHER":
            return queryset.filter(quiz__course__teacher=self.request.user)
        return queryset.filter(student=self.request.user)


class QuizAttemptDetailView(QuizResultView):
    pass


class QuizAttemptsListView(QuizAccessMixin, LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = QuizAttempt
    template_name = "tests/quiz_attempts.html"
    context_object_name = "attempts"
    paginate_by = 20

    def get_quiz(self):
        if not hasattr(self, "_quiz"):
            self._quiz = get_object_or_404(
                Quiz.objects.select_related("course", "course__teacher"),
                pk=self.kwargs["quiz_id"],
            )
        return self._quiz

    def test_func(self):
        quiz = self.get_quiz()
        user = self.request.user
        if user.role in ("ADMIN", "TEACHER"):
            return self.user_can_manage_quiz(quiz)
        return user.role == "STUDENT"

    def get_queryset(self):
        quiz = self.get_quiz()
        queryset = QuizAttempt.objects.select_related("quiz", "student").filter(
            quiz=quiz,
            completed_at__isnull=False,
        )

        if self.request.user.role == "STUDENT":
            queryset = queryset.filter(student=self.request.user)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["quiz"] = self.get_quiz()
        return context


class QuizAttemptsCSVExportView(QuizAccessMixin, LoginRequiredMixin, UserPassesTestMixin, View):
    def get_quiz(self):
        if not hasattr(self, "_quiz"):
            self._quiz = get_object_or_404(
                Quiz.objects.select_related("course", "course__teacher"),
                pk=self.kwargs["quiz_id"],
            )
        return self._quiz

    def test_func(self):
        user = self.request.user
        return user.role in ("ADMIN", "TEACHER") and self.user_can_manage_quiz(self.get_quiz())

    def get(self, request, quiz_id):
        quiz = self.get_quiz()
        attempts = QuizAttempt.objects.select_related("student").filter(
            quiz=quiz,
            completed_at__isnull=False,
        )

        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="quiz_{quiz.id}_attempts.csv"'
        response.write("\ufeff")

        writer = csv.writer(response)
        writer.writerow(["student username", "student email", "score", "passed", "completed_at"])

        for attempt in attempts:
            writer.writerow(
                [
                    attempt.student.username,
                    attempt.student.email,
                    attempt.score,
                    attempt.passed,
                    attempt.completed_at.strftime("%Y-%m-%d %H:%M:%S") if attempt.completed_at else "",
                ]
            )

        return response

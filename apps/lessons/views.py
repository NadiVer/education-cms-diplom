from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DeleteView, DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView

from apps.activity.models import ActivityLog
from apps.activity.services import create_activity
from apps.courses.models import Course, Enrollment

from .forms import LessonForm, LessonMaterialForm
from .models import Lesson, LessonMaterial, LessonProgress


class LessonAccessMixin:
    def get_course(self):
        if not hasattr(self, "_course"):
            self._course = get_object_or_404(Course, slug=self.kwargs["course_slug"])
        return self._course

    def user_can_manage_course(self, course):
        user = self.request.user
        return user.is_authenticated and (
            user.role == "ADMIN" or (user.role == "TEACHER" and course.teacher_id == user.id)
        )

    def user_is_enrolled_student(self, course):
        user = self.request.user
        return (
            user.is_authenticated
            and user.role == "STUDENT"
            and Enrollment.objects.filter(
                student=user,
                course=course,
                is_active=True,
            ).exists()
        )

    def user_can_view_lessons(self, course):
        return self.user_can_manage_course(course) or self.user_is_enrolled_student(course)


class LessonViewRequiredMixin(LessonAccessMixin, UserPassesTestMixin):
    def test_func(self):
        return self.user_can_view_lessons(self.get_course())


class LessonManageRequiredMixin(LessonAccessMixin, LoginRequiredMixin, UserPassesTestMixin):
    # Admins manage every lesson; teachers manage lessons only in their courses.
    def test_func(self):
        return self.user_can_manage_course(self.get_course())


class LessonMaterialManageRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def user_can_manage_lesson(self, lesson):
        user = self.request.user
        return user.role == "ADMIN" or (
            user.role == "TEACHER" and lesson.course.teacher_id == user.id
        )

    def get_lesson(self):
        if not hasattr(self, "_lesson"):
            lesson_id = self.kwargs.get("lesson_id")
            if lesson_id:
                self._lesson = get_object_or_404(
                    Lesson.objects.select_related("course"),
                    pk=lesson_id,
                )
            else:
                material = self.get_object()
                self._lesson = material.lesson
        return self._lesson

    def test_func(self):
        return self.user_can_manage_lesson(self.get_lesson())


class LessonListView(LessonViewRequiredMixin, ListView):
    model = Lesson
    template_name = "lessons/lesson_list.html"
    context_object_name = "lessons"

    def get_queryset(self):
        course = self.get_course()
        queryset = Lesson.objects.select_related("course").filter(course=course)
        if not self.user_can_manage_course(course):
            queryset = queryset.filter(is_published=True)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.get_course()
        context["course"] = course
        context["can_manage_lessons"] = self.user_can_manage_course(course)
        return context


class LessonDetailView(LessonViewRequiredMixin, DetailView):
    model = Lesson
    template_name = "lessons/lesson_detail.html"
    context_object_name = "lesson"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        course = self.get_course()
        queryset = Lesson.objects.select_related("course", "course__teacher").prefetch_related(
            "materials"
        ).filter(course=course)
        if not self.user_can_manage_course(course):
            queryset = queryset.filter(is_published=True)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.get_course()
        user = self.request.user
        context["course"] = course
        context["can_manage_lessons"] = self.user_can_manage_course(course)
        context["can_mark_completed"] = self.user_is_enrolled_student(course)
        context["is_completed"] = False
        context["materials"] = self.object.materials.all()

        quizzes = self.object.quizzes.all()
        if not context["can_manage_lessons"]:
            quizzes = quizzes.filter(is_published=True)
        context["quizzes"] = quizzes

        if context["can_mark_completed"]:
            context["is_completed"] = LessonProgress.objects.filter(
                student=user,
                lesson=self.object,
                is_completed=True,
            ).exists()

        return context


class LessonCreateView(LessonManageRequiredMixin, CreateView):
    model = Lesson
    form_class = LessonForm
    template_name = "lessons/lesson_form.html"

    def form_valid(self, form):
        form.instance.course = self.get_course()
        messages.success(self.request, "Урок создан.")
        response = super().form_valid(form)
        create_activity(
            self.request.user,
            ActivityLog.ActionType.LESSON_CREATED,
            f"Создан урок «{self.object.title}» в курсе «{self.object.course.title}».",
        )
        return response


class LessonUpdateView(LessonManageRequiredMixin, UpdateView):
    model = Lesson
    form_class = LessonForm
    template_name = "lessons/lesson_form.html"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Lesson.objects.filter(course=self.get_course())

    def form_valid(self, form):
        messages.success(self.request, "Урок обновлен.")
        return super().form_valid(form)


class LessonDeleteView(LessonManageRequiredMixin, DeleteView):
    model = Lesson
    template_name = "lessons/lesson_confirm_delete.html"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Lesson.objects.filter(course=self.get_course())

    def get_success_url(self):
        return reverse_lazy("lessons:list", kwargs={"course_slug": self.get_course().slug})

    def form_valid(self, form):
        messages.success(self.request, "Урок удален.")
        return super().form_valid(form)


class LessonCompleteView(LessonAccessMixin, LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.user_is_enrolled_student(self.get_course())

    def post(self, request, course_slug, slug):
        lesson = get_object_or_404(
            Lesson,
            course=self.get_course(),
            slug=slug,
            is_published=True,
        )
        progress, _ = LessonProgress.objects.get_or_create(
            student=request.user,
            lesson=lesson,
        )
        was_completed = progress.is_completed
        progress.is_completed = True
        progress.save(update_fields=["is_completed", "completed_at"])
        messages.success(request, "Урок отмечен как пройденный.")
        if not was_completed:
            create_activity(
                request.user,
                ActivityLog.ActionType.LESSON_COMPLETED,
                f"Завершён урок «{lesson.title}» в курсе «{lesson.course.title}».",
            )
        return redirect(lesson)


class LessonMaterialCreateView(LessonMaterialManageRequiredMixin, CreateView):
    model = LessonMaterial
    form_class = LessonMaterialForm
    template_name = "lessons/material_form.html"

    def form_valid(self, form):
        form.instance.lesson = self.get_lesson()
        messages.success(self.request, "Материал добавлен.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.get_lesson().get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["lesson"] = self.get_lesson()
        return context


class LessonMaterialUpdateView(LessonMaterialManageRequiredMixin, UpdateView):
    model = LessonMaterial
    form_class = LessonMaterialForm
    template_name = "lessons/material_form.html"

    def get_queryset(self):
        return LessonMaterial.objects.select_related("lesson", "lesson__course")

    def form_valid(self, form):
        messages.success(self.request, "Материал обновлен.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.lesson.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["lesson"] = self.object.lesson
        return context


class LessonMaterialDeleteView(LessonMaterialManageRequiredMixin, DeleteView):
    model = LessonMaterial
    template_name = "lessons/material_confirm_delete.html"

    def get_queryset(self):
        return LessonMaterial.objects.select_related("lesson", "lesson__course")

    def get_success_url(self):
        return self.object.lesson.get_absolute_url()

    def form_valid(self, form):
        messages.success(self.request, "Материал удален.")
        return super().form_valid(form)

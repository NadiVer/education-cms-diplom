from io import BytesIO

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Avg, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import DeleteView, DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from apps.activity.models import ActivityLog
from apps.activity.services import create_activity, create_activity_once

from .forms import CategoryForm, CourseForm, CourseReviewForm
from .models import Category, Course, CourseReview, Enrollment
from .services import calculate_course_completion


class TeacherOrAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    # Course management is intentionally limited to teaching staff and admins.
    def test_func(self):
        return self.request.user.role in ("ADMIN", "TEACHER")


class CourseListView(ListView):
    model = Course
    template_name = "courses/course_list.html"
    context_object_name = "courses"
    paginate_by = 6

    def get_queryset(self):
        queryset = Course.objects.select_related("category", "teacher")

        if self.request.user.is_authenticated and self.request.user.role == "TEACHER":
            queryset = queryset.filter(teacher=self.request.user)
        elif not self.request.user.is_authenticated or self.request.user.role == "STUDENT":
            queryset = queryset.filter(is_published=True)

        query = self.request.GET.get("q", "").strip()
        category_slug = self.request.GET.get("category", "").strip()

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )

        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["current_query"] = self.request.GET.get("q", "")
        context["current_category"] = self.request.GET.get("category", "")
        context["user_can_manage_courses"] = (
            self.request.user.is_authenticated
            and self.request.user.role in ("ADMIN", "TEACHER")
        )
        return context


class CourseDetailView(DetailView):
    model = Course
    template_name = "courses/course_detail.html"
    context_object_name = "course"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        queryset = Course.objects.select_related("category", "teacher")
        if self.request.user.is_authenticated and self.request.user.role == "TEACHER":
            queryset = queryset.filter(teacher=self.request.user)
        elif not self.request.user.is_authenticated or self.request.user.role == "STUDENT":
            queryset = queryset.filter(is_published=True)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["is_enrolled"] = False
        context["can_manage_course"] = False
        context["course_is_completed"] = False
        context["certificate_available"] = False

        if user.is_authenticated:
            context["is_enrolled"] = Enrollment.objects.filter(
                student=user,
                course=self.object,
                is_active=True,
            ).exists()
            context["can_manage_course"] = user.role == "ADMIN" or (
                user.role == "TEACHER" and self.object.teacher_id == user.id
            )

        lessons = self.object.lessons.all()
        if not context["can_manage_course"]:
            lessons = lessons.filter(is_published=True)
        context["lessons"] = lessons
        context["lessons_count"] = lessons.count()
        context["completed_lessons_count"] = 0
        context["progress_percent"] = 0

        if user.is_authenticated and user.role == "STUDENT" and context["is_enrolled"]:
            completion = calculate_course_completion(user, self.object)
            context["completed_lessons_count"] = completion["completed_lessons_count"]
            context["course_is_completed"] = completion["is_completed"]
            context["certificate_available"] = completion["is_completed"]
            if context["lessons_count"]:
                context["progress_percent"] = round(
                    context["completed_lessons_count"] * 100 / context["lessons_count"]
                )

        quizzes = self.object.quizzes.select_related("lesson").all()
        if not context["can_manage_course"]:
            quizzes = quizzes.filter(is_published=True)
        context["quizzes"] = quizzes

        reviews = self.object.reviews.select_related("student")
        rating_data = reviews.aggregate(average_rating=Avg("rating"))
        average_rating = rating_data["average_rating"] or 0
        user_review = None
        context["reviews"] = reviews
        context["reviews_count"] = reviews.count()
        context["average_rating"] = round(average_rating, 1)
        context["average_rating_rounded"] = round(average_rating)
        context["rating_scale"] = range(1, 6)

        if user.is_authenticated and user.role == "STUDENT":
            user_review = reviews.filter(student=user).first()

        context["user_review"] = user_review
        context["can_leave_review"] = (
            user.is_authenticated
            and user.role == "STUDENT"
            and context["course_is_completed"]
            and user_review is None
        )

        return context


class CourseCreateView(TeacherOrAdminRequiredMixin, CreateView):
    model = Course
    form_class = CourseForm
    template_name = "courses/course_form.html"

    def form_valid(self, form):
        # The current teacher/admin becomes the course owner at creation time.
        form.instance.teacher = self.request.user
        messages.success(self.request, "Курс создан.")
        response = super().form_valid(form)
        create_activity(
            self.request.user,
            ActivityLog.ActionType.COURSE_CREATED,
            f"Создан курс «{self.object.title}».",
        )
        return response


class CategoryCreateView(TeacherOrAdminRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "courses/category_form.html"
    success_url = reverse_lazy("courses:list")

    def form_valid(self, form):
        messages.success(self.request, "Категория создана.")
        return super().form_valid(form)


class CourseUpdateView(TeacherOrAdminRequiredMixin, UpdateView):
    model = Course
    form_class = CourseForm
    template_name = "courses/course_form.html"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        queryset = Course.objects.select_related("category", "teacher")
        if self.request.user.role == "TEACHER":
            queryset = queryset.filter(teacher=self.request.user)
        return queryset

    def form_valid(self, form):
        messages.success(self.request, "Курс обновлен.")
        return super().form_valid(form)


class CourseDeleteView(TeacherOrAdminRequiredMixin, DeleteView):
    model = Course
    template_name = "courses/course_confirm_delete.html"
    success_url = reverse_lazy("courses:list")
    slug_url_kwarg = "slug"

    def get_queryset(self):
        queryset = Course.objects.select_related("teacher")
        if self.request.user.role == "TEACHER":
            queryset = queryset.filter(teacher=self.request.user)
        return queryset

    def form_valid(self, form):
        messages.success(self.request, "Курс удален.")
        return super().form_valid(form)


class CourseEnrollView(LoginRequiredMixin, View):
    def post(self, request, slug):
        course = get_object_or_404(Course, slug=slug, is_published=True)

        if request.user.role != "STUDENT":
            messages.error(request, "Запись доступна только студентам.")
            return redirect(course)

        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={"is_active": True},
        )

        if not created and not enrollment.is_active:
            enrollment.is_active = True
            enrollment.save(update_fields=["is_active"])
            created = True

        if created:
            messages.success(request, "Вы записались на курс.")
            create_activity(
                request.user,
                ActivityLog.ActionType.COURSE_ENROLLED,
                f"Записался(ась) на курс «{course.title}».",
            )
        else:
            messages.info(request, "Вы уже записаны на этот курс.")

        return redirect(course)


class CourseCertificateView(LoginRequiredMixin, UserPassesTestMixin, View):
    def get_course(self):
        if not hasattr(self, "_course"):
            self._course = get_object_or_404(Course, slug=self.kwargs["slug"], is_published=True)
        return self._course

    def test_func(self):
        user = self.request.user
        if user.role != "STUDENT":
            return False
        completion = calculate_course_completion(user, self.get_course())
        return completion["is_completed"]

    def get(self, request, slug):
        course = self.get_course()
        student_name = request.user.get_full_name() or request.user.username
        teacher_name = course.teacher.get_full_name() or course.teacher.username
        completed_date = timezone.localdate().strftime("%d.%m.%Y")
        create_activity_once(
            request.user,
            ActivityLog.ActionType.CERTIFICATE_EARNED,
            f"Получен сертификат по курсу «{course.title}».",
        )

        buffer = BytesIO()
        page_size = landscape(A4)
        pdf = canvas.Canvas(buffer, pagesize=page_size)
        width, height = page_size

        # Register a Unicode-capable font for Cyrillic text in the PDF.
        try:
            pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
            font_name = "Arial"
        except Exception:
            font_name = "Helvetica"

        pdf.setFillColor(colors.HexColor("#f8fafc"))
        pdf.rect(0, 0, width, height, fill=True, stroke=False)

        pdf.setStrokeColor(colors.HexColor("#1d4ed8"))
        pdf.setLineWidth(5)
        pdf.rect(1.2 * cm, 1.2 * cm, width - 2.4 * cm, height - 2.4 * cm)

        pdf.setStrokeColor(colors.HexColor("#93c5fd"))
        pdf.setLineWidth(1)
        pdf.rect(1.7 * cm, 1.7 * cm, width - 3.4 * cm, height - 3.4 * cm)

        pdf.setFillColor(colors.HexColor("#1e293b"))
        pdf.setFont(font_name, 22)
        pdf.drawCentredString(width / 2, height - 3.2 * cm, "Education CMS")

        pdf.setFillColor(colors.HexColor("#1d4ed8"))
        pdf.setFont(font_name, 34)
        pdf.drawCentredString(width / 2, height - 5.0 * cm, "СЕРТИФИКАТ")

        pdf.setFillColor(colors.HexColor("#334155"))
        pdf.setFont(font_name, 16)
        pdf.drawCentredString(width / 2, height - 6.5 * cm, "Настоящим подтверждается, что")

        pdf.setFillColor(colors.HexColor("#0f172a"))
        pdf.setFont(font_name, 28)
        pdf.drawCentredString(width / 2, height - 8.1 * cm, student_name)

        pdf.setFillColor(colors.HexColor("#334155"))
        pdf.setFont(font_name, 18)
        pdf.drawCentredString(width / 2, height - 9.4 * cm, "успешно завершил(а) курс")

        pdf.setFillColor(colors.HexColor("#0f172a"))
        pdf.setFont(font_name, 24)
        pdf.drawCentredString(width / 2, height - 10.9 * cm, course.title)

        pdf.setFillColor(colors.HexColor("#475569"))
        pdf.setFont(font_name, 14)
        pdf.drawString(3 * cm, 3.2 * cm, f"Дата завершения: {completed_date}")
        pdf.drawRightString(width - 3 * cm, 3.2 * cm, f"Преподаватель: {teacher_name}")

        pdf.showPage()
        pdf.save()
        buffer.seek(0)

        response = HttpResponse(buffer, content_type="application/pdf")
        response["Content-Disposition"] = (
            f'inline; filename="certificate-{course.slug}-{request.user.id}.pdf"'
        )
        return response


class CourseReviewCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = CourseReview
    form_class = CourseReviewForm
    template_name = "courses/review_form.html"

    def get_course(self):
        if not hasattr(self, "_course"):
            self._course = get_object_or_404(Course, slug=self.kwargs["slug"], is_published=True)
        return self._course

    def test_func(self):
        user = self.request.user
        course = self.get_course()
        if user.role != "STUDENT":
            return False
        completion = calculate_course_completion(user, course)
        return completion["is_completed"] and not CourseReview.objects.filter(
            course=course,
            student=user,
        ).exists()

    def form_valid(self, form):
        form.instance.course = self.get_course()
        form.instance.student = self.request.user
        messages.success(self.request, "Отзыв сохранен.")
        response = super().form_valid(form)
        create_activity(
            self.request.user,
            ActivityLog.ActionType.REVIEW_ADDED,
            f"Добавлен отзыв к курсу «{self.object.course.title}» с оценкой {self.object.rating}/5.",
        )
        return response

    def get_success_url(self):
        return self.get_course().get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["course"] = self.get_course()
        return context


class CourseReviewUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = CourseReview
    form_class = CourseReviewForm
    template_name = "courses/review_form.html"

    def get_queryset(self):
        # A review can be edited only by the student who created it.
        return CourseReview.objects.select_related("course", "student").filter(
            student=self.request.user
        )

    def test_func(self):
        return self.request.user.role == "STUDENT"

    def form_valid(self, form):
        messages.success(self.request, "Отзыв обновлен.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.course.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["course"] = self.object.course
        return context


class CourseReviewDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = CourseReview
    template_name = "courses/review_confirm_delete.html"

    def get_queryset(self):
        queryset = CourseReview.objects.select_related("course", "student")
        if self.request.user.role == "ADMIN":
            return queryset
        return queryset.filter(student=self.request.user)

    def test_func(self):
        review = self.get_object()
        return self.request.user.role == "ADMIN" or review.student_id == self.request.user.id

    def form_valid(self, form):
        messages.success(self.request, "Отзыв удален.")
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.course.get_absolute_url()

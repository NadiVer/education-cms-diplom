from django.contrib import admin

from .models import Category, Course, CourseReview, Enrollment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "teacher",
        "is_published",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_published", "category", "created_at")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "description", "teacher__username", "teacher__email")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "is_active", "enrolled_at")
    list_filter = ("is_active", "enrolled_at")
    search_fields = ("student__username", "student__email", "course__title")


@admin.register(CourseReview)
class CourseReviewAdmin(admin.ModelAdmin):
    list_display = ("course", "student", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("course__title", "student__username", "student__email", "comment")
    readonly_fields = ("created_at",)

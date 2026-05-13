from django.contrib import admin

from .models import Lesson, LessonMaterial, LessonProgress


class LessonMaterialInline(admin.TabularInline):
    model = LessonMaterial
    extra = 1


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    inlines = [LessonMaterialInline]
    list_display = ("title", "course", "order", "is_published", "created_at")
    list_filter = ("is_published", "course", "created_at")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "content", "course__title")


@admin.register(LessonMaterial)
class LessonMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "lesson", "material_type", "uploaded_at")
    list_filter = ("material_type", "uploaded_at")
    search_fields = ("title", "description", "lesson__title")


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("student", "lesson", "is_completed", "completed_at")
    list_filter = ("is_completed", "completed_at")
    search_fields = ("student__username", "student__email", "lesson__title")

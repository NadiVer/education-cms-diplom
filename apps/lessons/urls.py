from django.urls import path

from .views import (
    LessonCompleteView,
    LessonCreateView,
    LessonDeleteView,
    LessonDetailView,
    LessonListView,
    LessonMaterialCreateView,
    LessonMaterialDeleteView,
    LessonMaterialUpdateView,
    LessonUpdateView,
)

app_name = "lessons"

urlpatterns = [
    path("<slug:course_slug>/", LessonListView.as_view(), name="list"),
    path("<slug:course_slug>/create/", LessonCreateView.as_view(), name="create"),
    path("<int:lesson_id>/materials/create/", LessonMaterialCreateView.as_view(), name="material_create"),
    path("materials/<int:pk>/edit/", LessonMaterialUpdateView.as_view(), name="material_update"),
    path("materials/<int:pk>/delete/", LessonMaterialDeleteView.as_view(), name="material_delete"),
    path("<slug:course_slug>/<slug:slug>/", LessonDetailView.as_view(), name="detail"),
    path(
        "<slug:course_slug>/<slug:slug>/complete/",
        LessonCompleteView.as_view(),
        name="complete",
    ),
    path(
        "<slug:course_slug>/<slug:slug>/edit/",
        LessonUpdateView.as_view(),
        name="update",
    ),
    path(
        "<slug:course_slug>/<slug:slug>/delete/",
        LessonDeleteView.as_view(),
        name="delete",
    ),
]

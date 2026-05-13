from django.urls import path

from .views import (
    CategoryCreateView,
    CourseCreateView,
    CourseDeleteView,
    CourseDetailView,
    CourseEnrollView,
    CourseCertificateView,
    CourseListView,
    CourseReviewCreateView,
    CourseReviewDeleteView,
    CourseReviewUpdateView,
    CourseUpdateView,
)

app_name = "courses"

urlpatterns = [
    path("", CourseListView.as_view(), name="list"),
    path("create/", CourseCreateView.as_view(), name="create"),
    path("categories/create/", CategoryCreateView.as_view(), name="category_create"),
    path("reviews/<int:pk>/edit/", CourseReviewUpdateView.as_view(), name="review_update"),
    path("reviews/<int:pk>/delete/", CourseReviewDeleteView.as_view(), name="review_delete"),
    path("<slug:slug>/certificate/", CourseCertificateView.as_view(), name="certificate"),
    path("<slug:slug>/review/", CourseReviewCreateView.as_view(), name="review_create"),
    path("<slug:slug>/", CourseDetailView.as_view(), name="detail"),
    path("<slug:slug>/edit/", CourseUpdateView.as_view(), name="update"),
    path("<slug:slug>/delete/", CourseDeleteView.as_view(), name="delete"),
    path("<slug:slug>/enroll/", CourseEnrollView.as_view(), name="enroll"),
]

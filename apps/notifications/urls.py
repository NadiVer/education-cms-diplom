from django.urls import path

from .views import (
    MarkAllNotificationsReadView,
    MarkNotificationReadView,
    NotificationDetailView,
    NotificationListView,
)

app_name = "notifications"

urlpatterns = [
    path("", NotificationListView.as_view(), name="list"),
    path("read-all/", MarkAllNotificationsReadView.as_view(), name="read_all"),
    path("<int:pk>/", NotificationDetailView.as_view(), name="detail"),
    path("<int:pk>/read/", MarkNotificationReadView.as_view(), name="read"),
]

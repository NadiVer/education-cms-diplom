from django.urls import path

from .views import (
    InboxView,
    MarkMessageReadView,
    MessageCreateView,
    MessageDetailView,
    ReplyMessageView,
    SentMessagesView,
)

app_name = "messages"

urlpatterns = [
    path("", InboxView.as_view(), name="inbox"),
    path("sent/", SentMessagesView.as_view(), name="sent"),
    path("create/", MessageCreateView.as_view(), name="create"),
    path("<int:pk>/", MessageDetailView.as_view(), name="detail"),
    path("<int:pk>/read/", MarkMessageReadView.as_view(), name="read"),
    path("<int:pk>/reply/", ReplyMessageView.as_view(), name="reply"),
]

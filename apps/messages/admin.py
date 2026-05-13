from django.contrib import admin

from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "sender", "recipient", "course", "is_read", "created_at")
    list_filter = ("is_read", "course", "created_at")
    search_fields = (
        "subject",
        "body",
        "sender__username",
        "sender__email",
        "recipient__username",
        "recipient__email",
    )
    readonly_fields = ("created_at",)

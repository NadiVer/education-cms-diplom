def unread_messages_count(request):
    if not request.user.is_authenticated:
        return {"unread_messages_count": 0}

    return {
        "unread_messages_count": request.user.received_messages.filter(
            is_read=False
        ).count()
    }

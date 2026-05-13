from django.db.models import Q

from .models import ActivityLog


def create_activity(user, action_type, description):
    if not user or not getattr(user, "is_authenticated", False):
        return None
    return ActivityLog.objects.create(
        user=user,
        action_type=action_type,
        description=description,
    )


def create_activity_once(user, action_type, description):
    if ActivityLog.objects.filter(
        user=user,
        action_type=action_type,
        description=description,
    ).exists():
        return None
    return create_activity(user, action_type, description)


def get_visible_activities(user):
    queryset = ActivityLog.objects.select_related("user")

    if not user.is_authenticated:
        return queryset.none()
    if user.role == "ADMIN":
        return queryset
    if user.role == "STUDENT":
        return queryset.filter(user=user)
    if user.role == "TEACHER":
        course_titles = list(user.teaching_courses.values_list("title", flat=True))
        query = Q(pk__in=[])
        for title in course_titles:
            query |= Q(description__icontains=title)
        return queryset.filter(query).distinct()

    return queryset.none()

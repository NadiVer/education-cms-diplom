from rest_framework import permissions


class IsAdminTeacherOrReadOnlyPublished(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user.is_authenticated and request.user.role in ("ADMIN", "TEACHER")

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user
        if not user.is_authenticated:
            return False
        if user.role == "ADMIN":
            return True

        teacher_id = getattr(obj, "teacher_id", None)
        if teacher_id is None and hasattr(obj, "course"):
            teacher_id = obj.course.teacher_id

        return user.role == "TEACHER" and teacher_id == user.id


class IsNotificationOwner(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj.recipient_id == request.user.id

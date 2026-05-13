from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from .models import ActivityLog
from .services import get_visible_activities


class ActivityListView(LoginRequiredMixin, ListView):
    model = ActivityLog
    template_name = "activity/activity_list.html"
    context_object_name = "activities"
    paginate_by = 20

    def get_queryset(self):
        return get_visible_activities(self.request.user)

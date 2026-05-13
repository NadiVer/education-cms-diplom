from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView

from apps.activity.models import ActivityLog
from apps.activity.services import create_activity

from .forms import MessageForm, ReplyMessageForm
from .models import Message


class InboxView(LoginRequiredMixin, ListView):
    model = Message
    template_name = "messages/inbox.html"
    context_object_name = "messages_list"
    paginate_by = 20

    def get_queryset(self):
        return Message.objects.select_related("sender", "recipient", "course").filter(
            recipient=self.request.user
        )


class SentMessagesView(LoginRequiredMixin, ListView):
    model = Message
    template_name = "messages/sent.html"
    context_object_name = "messages_list"
    paginate_by = 20

    def get_queryset(self):
        return Message.objects.select_related("sender", "recipient", "course").filter(
            sender=self.request.user
        )


class MessageDetailView(LoginRequiredMixin, DetailView):
    model = Message
    template_name = "messages/detail.html"
    context_object_name = "message"

    def get_queryset(self):
        return Message.objects.select_related("sender", "recipient", "course").filter(
            Q(sender=self.request.user) | Q(recipient=self.request.user)
        )


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    form_class = MessageForm
    template_name = "messages/form.html"
    success_url = reverse_lazy("messages:sent")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["sender"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.sender = self.request.user
        messages.success(self.request, "Сообщение отправлено.")
        response = super().form_valid(form)
        course_part = f" по курсу «{self.object.course.title}»" if self.object.course else ""
        create_activity(
            self.request.user,
            ActivityLog.ActionType.MESSAGE_SENT,
            f"Отправлено сообщение «{self.object.subject}»{course_part}.",
        )
        return response


class ReplyMessageView(LoginRequiredMixin, CreateView):
    model = Message
    form_class = ReplyMessageForm
    template_name = "messages/reply_form.html"
    success_url = reverse_lazy("messages:inbox")

    def get_original_message(self):
        if not hasattr(self, "_original_message"):
            self._original_message = get_object_or_404(
                Message.objects.select_related("sender", "recipient", "course"),
                pk=self.kwargs["pk"],
                recipient=self.request.user,
            )
        return self._original_message

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["original_message"] = self.get_original_message()
        return kwargs

    def get_reply_subject(self):
        subject = self.get_original_message().subject
        if subject.lower().startswith("re:"):
            return subject
        return f"Re: {subject}"

    def form_valid(self, form):
        original_message = self.get_original_message()
        form.instance.sender = self.request.user
        form.instance.recipient = original_message.sender
        form.instance.course = original_message.course
        form.instance.subject = self.get_reply_subject()
        messages.success(self.request, "Ответ отправлен.")
        response = super().form_valid(form)
        course_part = f" по курсу «{self.object.course.title}»" if self.object.course else ""
        create_activity(
            self.request.user,
            ActivityLog.ActionType.MESSAGE_SENT,
            f"Отправлен ответ «{self.object.subject}»{course_part}.",
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        original_message = self.get_original_message()
        context["original_message"] = original_message
        context["reply_recipient"] = original_message.sender
        context["reply_course"] = original_message.course
        context["reply_subject"] = self.get_reply_subject()
        return context


class MarkMessageReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        Message.objects.filter(
            pk=pk,
            recipient=request.user,
            is_read=False,
        ).update(is_read=True)
        messages.success(request, "Сообщение отмечено как прочитанное.")
        return redirect("messages:detail", pk=pk)

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from django import forms
from django.contrib.auth import get_user_model

from apps.courses.models import Course, Enrollment

from .models import Message

User = get_user_model()


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ("recipient", "course", "subject", "body")

    def __init__(self, *args, sender=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.sender = sender
        self.fields["recipient"].queryset = User.objects.none()
        self.fields["course"].queryset = Course.objects.none()

        if sender:
            if sender.role == "ADMIN":
                self.fields["recipient"].queryset = User.objects.exclude(pk=sender.pk)
                self.fields["course"].queryset = Course.objects.all()
                self.fields["course"].required = False
            elif sender.role == "TEACHER":
                self.fields["course"].queryset = Course.objects.filter(teacher=sender)
                self.fields["recipient"].queryset = User.objects.filter(
                    course_enrollments__course__teacher=sender,
                    course_enrollments__is_active=True,
                    role="STUDENT",
                ).distinct()
            elif sender.role == "STUDENT":
                enrolled_courses = Course.objects.filter(
                    enrollments__student=sender,
                    enrollments__is_active=True,
                )
                self.fields["course"].queryset = enrolled_courses
                self.fields["recipient"].queryset = User.objects.filter(
                    teaching_courses__in=enrolled_courses,
                    role="TEACHER",
                ).distinct()

        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Отправить"))

    def clean(self):
        cleaned_data = super().clean()
        recipient = cleaned_data.get("recipient")
        course = cleaned_data.get("course")

        if not self.sender or not recipient:
            return cleaned_data

        if self.sender == recipient:
            raise forms.ValidationError("Нельзя отправить сообщение самому себе.")

        if self.sender.role == "ADMIN":
            return cleaned_data

        if not course:
            raise forms.ValidationError("Для сообщения нужно выбрать курс.")

        if self.sender.role == "STUDENT":
            is_enrolled = Enrollment.objects.filter(
                student=self.sender,
                course=course,
                is_active=True,
            ).exists()
            if not is_enrolled or course.teacher_id != recipient.id:
                raise forms.ValidationError(
                    "Студент может писать только преподавателю курса, на который записан."
                )

        if self.sender.role == "TEACHER":
            if course.teacher_id != self.sender.id:
                raise forms.ValidationError("Преподаватель может писать только по своим курсам.")
            recipient_is_student = Enrollment.objects.filter(
                student=recipient,
                course=course,
                is_active=True,
            ).exists()
            if not recipient_is_student:
                raise forms.ValidationError(
                    "Преподаватель может писать только студентам своего курса."
                )

        return cleaned_data


class ReplyMessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ("body",)

    def __init__(self, *args, original_message=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_message = original_message
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Отправить ответ"))

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from django import forms

from apps.courses.models import Course
from apps.lessons.models import Lesson

from .models import AnswerOption, Question, Quiz


class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = (
            "title",
            "course",
            "lesson",
            "description",
            "passing_score",
            "is_published",
        )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

        if user and user.is_authenticated and user.role == "TEACHER":
            self.fields["course"].queryset = Course.objects.filter(teacher=user)
            self.fields["lesson"].queryset = Lesson.objects.filter(course__teacher=user)
        else:
            self.fields["course"].queryset = Course.objects.all()
            self.fields["lesson"].queryset = Lesson.objects.select_related("course").all()

        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Сохранить"))

    def clean(self):
        cleaned_data = super().clean()
        course = cleaned_data.get("course")
        lesson = cleaned_data.get("lesson")

        if lesson and course and lesson.course_id != course.id:
            raise forms.ValidationError("Выбранный урок должен относиться к выбранному курсу.")

        if self.user and self.user.role == "TEACHER" and course and course.teacher_id != self.user.id:
            raise forms.ValidationError("Преподаватель может создавать тесты только для своих курсов.")

        return cleaned_data


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ("text", "order")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Сохранить"))


class AnswerOptionForm(forms.ModelForm):
    class Meta:
        model = AnswerOption
        fields = ("text", "is_correct")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Сохранить"))

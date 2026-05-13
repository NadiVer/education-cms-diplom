from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from django import forms

from .models import Category, Course, CourseReview


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "slug", "description")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Сохранить"))


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = (
            "title",
            "slug",
            "description",
            "category",
            "cover_image",
            "is_published",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.attrs = {"enctype": "multipart/form-data"}
        self.helper.add_input(Submit("submit", "Сохранить"))


class CourseReviewForm(forms.ModelForm):
    class Meta:
        model = CourseReview
        fields = ("rating", "comment")
        widgets = {
            "rating": forms.RadioSelect(
                choices=[(value, f"{value} звезд") for value in range(1, 6)]
            ),
            "comment": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Сохранить отзыв"))

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from django import forms

from .models import Lesson, LessonMaterial


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = (
            "title",
            "slug",
            "content",
            "video_url",
            "order",
            "is_published",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Сохранить"))


class LessonMaterialForm(forms.ModelForm):
    class Meta:
        model = LessonMaterial
        fields = (
            "title",
            "material_type",
            "file",
            "url",
            "description",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.attrs = {"enctype": "multipart/form-data"}
        self.helper.add_input(Submit("submit", "Сохранить"))

    def clean(self):
        cleaned_data = super().clean()
        material_type = cleaned_data.get("material_type")
        file = cleaned_data.get("file")
        url = cleaned_data.get("url")

        if material_type in (
            LessonMaterial.MaterialType.FILE,
            LessonMaterial.MaterialType.IMAGE,
        ) and not file:
            raise forms.ValidationError("Для файла или изображения нужно загрузить файл.")

        if material_type in (
            LessonMaterial.MaterialType.LINK,
            LessonMaterial.MaterialType.VIDEO,
        ) and not url:
            raise forms.ValidationError("Для ссылки или видео нужно указать URL.")

        if material_type == LessonMaterial.MaterialType.VIDEO and file:
            raise forms.ValidationError("Видео добавляется только как URL, без загрузки файла.")

        return cleaned_data

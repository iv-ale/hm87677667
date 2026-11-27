from django import forms

from .models import Product

# Разрешённые форматы и максимальный размер файла (задание «Проверка»)
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_PHOTO_SIZE = 2 * 1024 * 1024  # 2 МБ


class ProductForm(forms.ModelForm):
    """Форма добавления товара с фото через request.FILES."""

    class Meta:
        model = Product
        fields = ["name", "price", "description", "photo"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Например, наушники"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Классы для аккуратного вида (стили в style.css)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "form-check-input")
            else:
                widget.attrs.setdefault("class", "form-control")

    def clean_photo(self):
        """Только jpg/png/webp и не больше 2 МБ — ошибка показывается в форме."""
        photo = self.cleaned_data.get("photo")
        if not photo:
            return photo

        # Расширение файла
        ext = "." + photo.name.rsplit(".", 1)[-1].lower() if "." in photo.name else ""
        if ext not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError(
                "Можно загружать только изображения jpg, png или webp."
            )

        # Размер файла
        if photo.size > MAX_PHOTO_SIZE:
            raise forms.ValidationError("Фото не должно быть больше 2 МБ.")

        return photo

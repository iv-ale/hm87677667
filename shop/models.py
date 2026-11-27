from django.db import models


class Product(models.Model):
    """Товар с фото (домашнее задание: ModelForm + request.FILES)."""

    name = models.CharField("Название", max_length=200)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    description = models.TextField("Описание", blank=True)
    photo = models.ImageField("Фото", upload_to="products/%Y/%m/%d/", blank=True)
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self) -> str:
        return self.name

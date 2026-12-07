from django.conf import settings
from django.db import models


class Post(models.Model):
    """Пост блога (Урок 56): автор — пользователь, владелец прав."""

    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Текст")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Автор",
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Пост"
        verbose_name_plural = "Посты"

    def __str__(self) -> str:
        return self.title

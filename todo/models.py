from django.db import models


class Task(models.Model):
    """Задача списка To-Do."""

    class Priority(models.TextChoices):
        LOW = "low", "Низкий"
        MEDIUM = "medium", "Средний"
        HIGH = "high", "Высокий"

    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    done = models.BooleanField("Выполнена", default=False)
    # Приоритет задачи: низкий / средний / высокий, по умолчанию средний.
    priority = models.CharField(
        "Приоритет",
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"

    def __str__(self) -> str:
        return f"[{self.get_priority_display()}] {self.title}"

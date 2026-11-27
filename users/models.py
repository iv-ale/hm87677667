from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Профиль пользователя с аватаркой (связь OneToOne с User)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Пользователь",
    )
    avatar = models.ImageField(
        "Аватарка",
        upload_to="avatars/%Y/%m/%d/",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self) -> str:
        return f"Профиль: {self.user.username}"

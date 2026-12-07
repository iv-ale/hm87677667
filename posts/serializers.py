from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from posts.models import Post

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """Регистрация: пароль write_only и валидируется (минимум 8 символов)."""

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        # create_user хеширует пароль — в ответ он никогда не попадает.
        return User.objects.create_user(**validated_data)


class MeSerializer(serializers.ModelSerializer):
    """Данные текущего пользователя (GET /api/me/)."""

    class Meta:
        model = User
        fields = ("id", "username", "email", "date_joined")
        read_only_fields = fields


class PostSerializer(serializers.ModelSerializer):
    """Пост: owner заполняется автоматически в perform_create."""

    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Post
        fields = ("id", "title", "content", "owner", "created_at", "updated_at")
        read_only_fields = ("id", "owner", "created_at", "updated_at")

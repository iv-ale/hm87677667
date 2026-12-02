from datetime import date

from rest_framework import serializers

from .models import Author, Book


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "bio", "email", "birth_date"]
        read_only_fields = ["id"]


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "publication_year",
            "pages",
            "author",
            "author_name",
            "in_stock",
            "status",
        ]
        read_only_fields = ["id"]

    def validate_publication_year(self, value):
        """Год издания не больше текущего года."""
        if value > date.today().year:
            raise serializers.ValidationError(
                f"Год издания не может быть больше {date.today().year}."
            )
        return value

    def validate_pages(self, value):
        """Количество страниц должно быть больше 0."""
        if value <= 0:
            raise serializers.ValidationError("Количество страниц должно быть больше 0.")
        return value

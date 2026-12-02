from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    """CRUD авторов: /api/authors/."""

    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    @action(detail=True, methods=["get"], url_path="books")
    def books(self, request, pk=None):
        """GET /api/authors/<id>/books/ — книги автора."""
        author = self.get_object()
        serializer = BookSerializer(author.books.all(), many=True)
        return Response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    """CRUD книг: /api/books/."""

    queryset = Book.objects.all()
    serializer_class = BookSerializer


class AuthorAPIView(APIView):
    """Ручная реализация CRUD для авторов (Челлендж: сравнение объёма кода).

    GET/POST     /api/authors-manual/
    GET/PUT/DELETE /api/authors-manual/<id>/
    """

    def get(self, request, pk=None):
        if pk is None:
            authors = Author.objects.all()
            return Response(AuthorSerializer(authors, many=True).data)
        author = Author.objects.filter(pk=pk).first()
        if author is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(AuthorSerializer(author).data)

    def post(self, request):
        serializer = AuthorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def put(self, request, pk):
        author = Author.objects.filter(pk=pk).first()
        if author is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = AuthorSerializer(author, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        author = Author.objects.filter(pk=pk).first()
        if author is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        author.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

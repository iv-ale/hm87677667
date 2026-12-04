from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import BookFilter, UnicodeSearchFilter
from .models import Author, Book
from .pagination import (
    LimitedResultsSetPagination,
    StandardResultsSetPagination,
    TotalPagesPagination,
)
from .serializers import AuthorSerializer, BookSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    """CRUD авторов: /api/authors/ (пагинация по limit/offset)."""

    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    pagination_class = LimitedResultsSetPagination
    filter_backends = [DjangoFilterBackend, UnicodeSearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'email']
    ordering_fields = ['name', 'birth_date']
    ordering = ['name']

    @action(detail=True, methods=["get"], url_path="books")
    def books(self, request, pk=None):
        """GET /api/authors/<id>/books/ — книги автора."""
        author = self.get_object()
        serializer = BookSerializer(author.books.all(), many=True)
        return Response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    """CRUD книг: /api/books/ + фильтрация, поиск, сортировка, пагинация.

    Запросы:
        /api/books/?author=1&year_min=1990&year_max=2010   фильтры
        /api/books/?search=роман                           поиск
        /api/books/?ordering=-publication_year             сортировка
        /api/books/?page=2&page_size=5                     страницы
        /api/books/paged/?page=2                           собственный пагинатор
    """

    # select_related("author") — один SQL-запрос вместо N (Челлендж: оптимизация).
    queryset = Book.objects.select_related('author')
    serializer_class = BookSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [
        DjangoFilterBackend,
        UnicodeSearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = BookFilter
    search_fields = ['title', 'author__name', 'author__bio']
    ordering_fields = ['title', 'publication_year', 'pages']
    ordering = ['title']

    @action(
        detail=False,
        methods=['get'],
        url_path='paged',
        pagination_class=TotalPagesPagination,
    )
    def paged(self, request, *args, **kwargs):
        """GET /api/books/paged/ — ответ с total_pages и current_page."""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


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

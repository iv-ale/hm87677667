"""Классы пагинации API библиотеки (Урок 55)."""
from rest_framework.pagination import LimitOffsetPagination, PageNumberPagination
from rest_framework.response import Response


class StandardResultsSetPagination(PageNumberPagination):
    """Постраничный режим: 5 объектов на страницу, ?page=N.

    Класс по умолчанию: /api/books/?page=2
    Размер страницы можно менять запросом: /api/books/?page_size=20
    """

    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 50


class LimitedResultsSetPagination(LimitOffsetPagination):
    """Смещение: ?limit=5&offset=10 (Уровень 2 — LimitOffsetPagination).

    Удобно «листать» данные без номера страницы: следующая порция —
    тот же запрос со сдвинутым offset.
    """

    default_limit = 5
    max_limit = 50


class TotalPagesPagination(PageNumberPagination):
    """Челлендж: собственный пагинация, в ответе total_pages и current_page."""

    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 50

    def get_paginated_response(self, data):
        return Response({
            'count': self.page.paginator.count,
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'page_size': self.get_page_size(self.request),
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })

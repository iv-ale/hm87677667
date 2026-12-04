"""Фильтры и поисковый бэкенд каталога библиотеки (Урок 55)."""
import re

import django_filters
from rest_framework import filters

from .models import Author, Book


class UnicodeSearchFilter(filters.SearchFilter):
    """Поиск без учёта регистра с поддержкой кириллицы.

    По умолчанию SearchFilter строит `icontains`, а в SQLite оператор LIKE
    сравнивает регистр только для символов ASCII — «?search=преступление»
    не находило бы русские названия. Lookup `iregex` сравнивает регистр через
    Python re.IGNORECASE, поэтому работает на любом языке.
    """

    default_lookup = 'iregex'

    def get_search_terms(self, request):
        # Экранируем спецсимволы regex: ищем как обычную подстроку.
        return [re.escape(term) for term in super().get_search_terms(request)]


class BookFilter(django_filters.FilterSet):
    """FilterSet книг: точные значения, диапазоны и выборки по полям.

    Примеры запросов:
        /api/books/?author=1
        /api/books/?year=1998
        /api/books/?year_min=1990&year_max=2010
        /api/books/?pages_min=100&pages_max=500
        /api/books/?in_stock=true&status=available
    """

    author = django_filters.ModelChoiceFilter(queryset=Author.objects.all())
    year = django_filters.NumberFilter(field_name='publication_year')
    year_min = django_filters.NumberFilter(
        field_name='publication_year', lookup_expr='gte'
    )
    year_max = django_filters.NumberFilter(
        field_name='publication_year', lookup_expr='lte'
    )
    pages_min = django_filters.NumberFilter(field_name='pages', lookup_expr='gte')
    pages_max = django_filters.NumberFilter(field_name='pages', lookup_expr='lte')

    class Meta:
        model = Book
        fields = ['author', 'status', 'in_stock']

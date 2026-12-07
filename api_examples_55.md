# Урок 55 — проверенные URL и примеры ответов

## `/api/books/`

*HTTP 200* — пагинация по 5: count=42, results=5, previous=null; count=42, в ответе 5 объект(ов) на странице.

```json
{
  "count": 42,
  "next": "http://127.0.0.1:8000/api/books/?page=2",
  "previous": null,
  "results": [
    {
      "id": 4,
      "title": "Анна Каренина",
      "publication_year": 1877,
      "pages": 864,
      "author": 2,
      "author_name": "Толстой",
      "in_stock": false,
      "status": "written_off"
    },
    {
      "id": 12,
      "title": "Анна Каренина",
      "publication_year": 1878,
      "pages": 864,
      "author": 4,
      "author_name": "Александр Пушкин",
      "in_stock": true,
      "status": "available"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?page=3`

*HTTP 200* — третья страница, next/previous на месте; count=42, в ответе 5 объект(ов) на странице.

```json
{
  "count": 42,
  "next": "http://127.0.0.1:8000/api/books/?page=4",
  "previous": "http://127.0.0.1:8000/api/books/?page=2",
  "results": [
    {
      "id": 21,
      "title": "Двенадцать стульев",
      "publication_year": 1928,
      "pages": 480,
      "author": 8,
      "author_name": "Артур Конан Дойл",
      "in_stock": false,
      "status": "written_off"
    },
    {
      "id": 20,
      "title": "Двойник",
      "publication_year": 1846,
      "pages": 368,
      "author": 7,
      "author_name": "Ильф и Петров",
      "in_stock": false,
      "status": "issued"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?author=1`

*HTTP 200* — фильтр по автору (DjangoFilterBackend); count=2, в ответе 2 объект(ов) на странице.

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Евгений Онегин",
      "publication_year": 1833,
      "pages": 448,
      "author": 1,
      "author_name": "Пушкин",
      "in_stock": true,
      "status": "available"
    },
    {
      "id": 2,
      "title": "Капитанская дочка",
      "publication_year": 1836,
      "pages": 256,
      "author": 1,
      "author_name": "Пушкин",
      "in_stock": false,
      "status": "issued"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?year_min=1830&year_max=1900`

*HTTP 200* — диапазон годов через NumberFilter; count=33, в ответе 5 объект(ов) на странице.

```json
{
  "count": 33,
  "next": "http://127.0.0.1:8000/api/books/?page=2&year_max=1900&year_min=1830",
  "previous": null,
  "results": [
    {
      "id": 4,
      "title": "Анна Каренина",
      "publication_year": 1877,
      "pages": 864,
      "author": 2,
      "author_name": "Толстой",
      "in_stock": false,
      "status": "written_off"
    },
    {
      "id": 12,
      "title": "Анна Каренина",
      "publication_year": 1878,
      "pages": 864,
      "author": 4,
      "author_name": "Александр Пушкин",
      "in_stock": true,
      "status": "available"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?pages_min=100&pages_max=300`

*HTTP 200* — диапазон по количеству страниц; count=8, в ответе 5 объект(ов) на странице.

```json
{
  "count": 8,
  "next": "http://127.0.0.1:8000/api/books/?page=2&pages_max=300&pages_min=100",
  "previous": null,
  "results": [
    {
      "id": 27,
      "title": "Знак четырёх",
      "publication_year": 1890,
      "pages": 208,
      "author": 4,
      "author_name": "Александр Пушкин",
      "in_stock": true,
      "status": "available"
    },
    {
      "id": 2,
      "title": "Капитанская дочка",
      "publication_year": 1836,
      "pages": 256,
      "author": 1,
      "author_name": "Пушкин",
      "in_stock": false,
      "status": "issued"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?search=преступление`

*HTTP 200* — поиск без учёта регистра (кириллица); count=2, в ответе 2 объект(ов) на странице.

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 5,
      "title": "Преступление и наказание",
      "publication_year": 1866,
      "pages": 608,
      "author": 3,
      "author_name": "Достоевский",
      "in_stock": true,
      "status": "available"
    },
    {
      "id": 15,
      "title": "Преступление и наказание",
      "publication_year": 1866,
      "pages": 608,
      "author": 7,
      "author_name": "Ильф и Петров",
      "in_stock": false,
      "status": "issued"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?ordering=-publication_year`

*HTTP 200* — сортировка по году (убывание); count=42, в ответе 5 объект(ов) на странице.

```json
{
  "count": 42,
  "next": "http://127.0.0.1:8000/api/books/?ordering=-publication_year&page=2",
  "previous": null,
  "results": [
    {
      "id": 42,
      "title": "Как закалялась сталь",
      "publication_year": 1934,
      "pages": 416,
      "author": 4,
      "author_name": "Александр Пушкин",
      "in_stock": true,
      "status": "available"
    },
    {
      "id": 22,
      "title": "Золотой телёнок",
      "publication_year": 1931,
      "pages": 456,
      "author": 4,
      "author_name": "Александр Пушкин",
      "in_stock": true,
      "status": "available"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/?author=3&ordering=pages&page_size=3`

*HTTP 200* — фильтр + сортировка + своя страница вместе; count=2, в ответе 2 объект(ов) на странице.

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 6,
      "title": "Идиот",
      "publication_year": 1869,
      "pages": 576,
      "author": 3,
      "author_name": "Достоевский",
      "in_stock": false,
      "status": "issued"
    },
    {
      "id": 5,
      "title": "Преступление и наказание",
      "publication_year": 1866,
      "pages": 608,
      "author": 3,
      "author_name": "Достоевский",
      "in_stock": true,
      "status": "available"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/authors/?limit=2&offset=1`

*HTTP 200* — LimitOffsetPagination на /api/authors/; count=8, в ответе 2 объект(ов) на странице.

```json
{
  "count": 8,
  "next": "http://127.0.0.1:8000/api/authors/?limit=2&offset=3",
  "previous": "http://127.0.0.1:8000/api/authors/?limit=2",
  "results": [
    {
      "id": 8,
      "name": "Артур Конан Дойл",
      "bio": "Создатель детектива Шерлока Холмса.",
      "email": "артур@example.com",
      "birth_date": null
    },
    {
      "id": 3,
      "name": "Достоевский",
      "bio": "Русский писатель",
      "email": "dostoevsky@example.com",
      "birth_date": null
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

## `/api/books/paged/?page=3`

*HTTP 200* — свой пагинатор: total_pages, current_page; count=42, в ответе 5 объект(ов) на странице.

```json
{
  "count": 42,
  "total_pages": 9,
  "current_page": 3,
  "page_size": 5,
  "next": "http://127.0.0.1:8000/api/books/paged/?page=4",
  "previous": "http://127.0.0.1:8000/api/books/paged/?page=2",
  "results": [
    {
      "id": 21,
      "title": "Двенадцать стульев",
      "publication_year": 1928,
      "pages": 480,
      "author": 8,
      "author_name": "Артур Конан Дойл",
      "in_stock": false,
      "status": "written_off"
    },
    {
      "id": 20,
      "title": "Двойник",
      "publication_year": 1846,
      "pages": 368,
      "author": 7,
      "author_name": "Ильф и Петров",
      "in_stock": false,
      "status": "issued"
    }
  ],
  "_показаны первые 2 объекта из страницы": ""
}
```

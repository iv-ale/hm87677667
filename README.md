# Урок 54 — CRUD API интерфейсов (Django REST Framework)

## Эндпоинты

| Метод | URL | Описание |
|---|---|---|
| GET/POST | `/api/authors/` | список / создание автора |
| GET/PUT/PATCH/DELETE | `/api/authors/<id>/` | автор по id |
| GET | `/api/authors/<id>/books/` | книги автора (`@action(detail=True)`) |
| GET/POST | `/api/books/` | список / создание книги |
| GET/PUT/PATCH/DELETE | `/api/books/<id>/` | книга по id |
| GET/POST | `/api/authors-manual/` | ручной CRUD через `APIView` (Челлендж) |
| GET/PUT/DELETE | `/api/authors-manual/<id>/` | ручной CRUD через `APIView` |

Файлы: `books/serializers.py`, `books/views.py`, `books/urls.py`.

## Уровень 2 — валидация и вложенные данные

- `validate_publication_year`: год не больше текущего.
- `validate_pages`: страницы > 0.
- `author_name = serializers.CharField(source="author.name", read_only=True)` — имя автора в ответе книги.

## Уровень 3 — сравнение объёма кода (APIView vs ModelViewSet)

| Реализация | Строк кода (views + serializers + urls) |
|---|---|
| ModelViewSet + DefaultRouter (`AuthorViewSet`, `BookViewSet`) | ~20 строк на оба ресурса |
| APIView вручную (`AuthorAPIView`: get/post/put/delete) | ~35 строк на один ресурс |

Вывод: `ModelViewSet` + `Router` дают полный CRUD (список, создание, чтение,
обновление, удаление, detail-маршруты) почти без кода; `APIView` даёт полный
контроль, но CRUD-логику (404, валидация, ответы) нужно писать вручную —
кода в ~2 раза больше на один ресурс.

## Тесты

```bash
python manage.py test books
```

3 теста `APITestCase`: создание книги, получение списка, ошибка валидации
(плюс 5 существующих тестов админки — всего 8, все проходят).

## Postman

Импортируй `postman_collection.json` — коллекция запросов ко всем эндпоинтам.

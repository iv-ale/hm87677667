# Урок 56 — Авторизация: JWT-токены, сессии и права доступа

Защита API: регистрация, вход по JWT-токену и права доступа на разные действия.
(Урок 55 — DRF: фильтрация, поиск и пагинация — ниже.)

## Установлено и подключено

```bash
pip install djangorestframework-simplejwt   # записано в requirements.txt
```

**config/settings.py**

```python
INSTALLED_APPS += [
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",   # blacklist для logout
    "posts",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",  # без токена — чтение
    ],
    # ... остальные настройки Урока 55
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),   # access живёт недолго
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),      # refresh — для нового access
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}
```

## Эндпоинты (новые, приложение `posts/`)

| URL | Метод | Что делает |
|---|---|---|
| `/api/register/` | POST | регистрация: `create_user`, пароль `write_only`, минимум 8 символов |
| `/api/token/` | POST | пара токенов (SimpleJWT `TokenObtainPairView`) |
| `/api/token/refresh/` | POST | новый access по refresh |
| `/api/logout/` | POST | refresh в blacklist (SimpleJWT `TokenBlacklistView`) |
| `/api/me/` | GET | данные текущего пользователя (нужен `Authorization: Bearer <access>`) |
| `/api/posts/` | GET/POST | список постов: читать все, создавать — только с токеном |
| `/api/posts/<id>/` | GET/PUT/PATCH/DELETE | пост: изменяет/удаляет только автор |

**Аутентификация vs авторизация:** аутентификация — *кто ты* (логин/токен),
авторизация — *что тебе можно* (права). Сессии хранят состояние на сервере,
JWT — сервер ничего не хранит, клиент присылает токен в заголовке
`Authorization: Bearer <token>`.

## Права доступа

| Класс | Где применяется |
|---|---|
| `AllowAny` | `/api/register/`, `/api/token/` |
| `IsAuthenticated` | `/api/me/` |
| `IsAuthenticatedOrReadOnly` | `/api/posts/` — без токена только чтение |
| `IsOwnerOrReadOnly` (свой, `posts/permissions.py`) | объектные права: менять/удалять пост может только автор; **модератор** (группа Django `moderator`) может удалять любые посты |

`owner` заполняется автоматически в `perform_create`:

```python
def perform_create(self, serializer):
    serializer.save(owner=self.request.user)
```

## Проверенные запросы

Полные примеры ответов — в **[api_examples_56.md](api_examples_56.md)**,
скриншоты — в `screenshots/56-*.png` (регистрация, токен, 401, 403, 200).

| # | Запрос | Результат |
|---|---|---|
| 1 | `POST /api/register/` | `201`, пароля в ответе нет |
| 2 | `POST /api/token/` | `200`, `access` (15 мин) + `refresh` (7 дней) |
| 3 | `POST /api/posts/` без токена | `401` |
| 4 | `POST /api/posts/` с токеном | `201`, `owner` = текущий пользователь |
| 5 | `PATCH` чужого поста | `403` |
| 6 | `PATCH` своего поста | `200` |
| 7 | `GET /api/me/` с токеном | `200`, данные пользователя |
| 8 | `POST /api/logout/`, потом `token/refresh/` | `205` → `401` (refresh в blacklist) |
| 9 | модератор удаляет чужой пост | `204` |
| 10 | обычный юзер удаляет чужой пост | `403` |

Переснять скриншоты и примеры ответов (сервер должен быть запущен):

```bash
python manage.py runserver
python make_screenshots_56.py
```

## Запуск

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

В Postman: `POST /api/token/` → скопировать `access` → в запросах к `/api/posts/`
и `/api/me/` добавить заголовок `Authorization: Bearer <access>`.

---

# Урок 55 — DRF: фильтрация, поиск и пагинация

API «Библиотека» (`/api/books/`, `/api/authors/`) теперь отдаёт только нужные
данные: фильтрует, ищет, сортировку и разбивает ответ на страницы.

## Установлено и подключено

```bash
pip install django-filter        # записано в requirements.txt
```

**config/settings.py**

```python
INSTALLED_APPS += ["django_filters"]

REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 5,   # пагинация по 5 объектов (Уровень 1)
}
```

**Новые файлы:** `books/filters.py` (FilterSet + поиск), `books/pagination.py`
(3 класса пагинации), `books/management/commands/seed_books.py` (тестовые данные).

## Пагинация: три класса и чем отличаются

| Класс | Где | Как задаётся порция | Ответ |
|---|---|---|---|
| `StandardResultsSetPagination` (`PageNumberPagination`) | `/api/books/` | `?page=2&page_size=5` — номер страницы, 5 объектов | `count, next, previous, results` |
| `LimitedResultsSetPagination` (`LimitOffsetPagination`) | `/api/authors/` | `?limit=2&offset=1` — сколько взять и с какого смещения | `count, next, previous, results` |
| `TotalPagesPagination` (свой, Челлендж) | `/api/books/paged/` | `?page=3` | `count, total_pages, current_page, page_size, next, previous, results` |

**Разница:** `PageNumberPagination` листает по номеру страницы — удобно для
«← → страница», но клиенту заранее неизвестно, сколько их всего; в ответе только
ссылки `next/previous`. `LimitOffsetPagination` не знает про страницы вообще —
берёт кусок `limit` записей со смещения `offset`, поэтому одинаково работает и
для «показать ещё», и для бесконечной прокрутки; недостаток — на больших
смещениях запрос считает всё предыдущее. Свой класс добавляет к обычной
постраничной навигации метрики `total_pages`/`current_page`, чтобы клиент рисовал
пагинатор «3 из 9» одним запросом.

## Фильтры, поиск, сортировка

`books/filters.py`:

```python
class BookFilter(django_filters.FilterSet):
    author    = ModelChoiceFilter(...)                       # ?author=1
    year      = NumberFilter(field_name='publication_year')  # ?year=1998
    year_min  = NumberFilter(field_name='publication_year', lookup_expr='gte')
    year_max  = NumberFilter(field_name='publication_year', lookup_expr='lte')
    pages_min = NumberFilter(field_name='pages', lookup_expr='gte')
    pages_max = NumberFilter(field_name='pages', lookup_expr='lte')
    # + status, in_stock (Meta.fields)
```

`books/views.py` (по аналогии с примером урока):

```python
filter_backends = [DjangoFilterBackend, UnicodeSearchFilter, filters.OrderingFilter]
filterset_class  = BookFilter
search_fields    = ["title", "author__name", "author__bio"]
ordering_fields  = ["title", "publication_year", "pages"]
queryset         = Book.objects.select_related("author")
```

| Параметр | Пример | Что делает |
|---|---|---|
| `?author=` / `?status=` / `?in_stock=` | `/api/books/?author=1` | точный фильтр (`DjangoFilterBackend`) |
| `?year_min=&year_max=` | `/api/books/?year_min=1830&year_max=1900` | диапазон годов (`gte`/`lte`) |
| `?pages_min=&pages_max=` | `/api/books/?pages_min=100&pages_max=300` | диапазон страниц |
| `?search=` | `/api/books/?search=преступление` | поиск по названию и автору |
| `?ordering=` | `/api/books/?ordering=-publication_year` | сортировка (`-` = убывание) |
| `?page=` / `?limit=&offset=` | `/api/books/?page=3` | страницы |

> **Почему не обычный `SearchFilter`:** в SQLite `LIKE` сравнивает регистр только
> для ASCII, поэтому `?search=преступление` не находило русские названия.
> `UnicodeSearchFilter` использует lookup `iregex` (сравнение регистра через
> `re.IGNORECASE` в Python) и экранирует спецсимволы regex — поиск работает на
> любом языке. На Postgres/MySQL достаточно штатного `SearchFilter`.

## Тестовые данные (≥ 30 записей)

```bash
python manage.py seed_books   # 8 авторов, 42 книги (идемпотентно)
```

## Проверенные URL (10 штук)

Полные примеры ответов — в **[api_examples_55.md](api_examples_55.md)**,
скриншоты browsable API — в `screenshots/55-*.png`.

| # | URL | Проверяем | Результат |
|---|---|---|---|
| 1 | `/api/books/` | пагинация по 5 | `count=42`, в странице 5, `previous=null` |
| 2 | `/api/books/?page=3` | переходы страниц | `next=page=4`, `previous=page=2` |
| 3 | `/api/books/?author=1` | фильтр по автору | `count=2` |
| 4 | `/api/books/?year_min=1830&year_max=1900` | диапазон годов | `count=33` |
| 5 | `/api/books/?pages_min=100&pages_max=300` | диапазон страниц | `count=8` |
| 6 | `/api/books/?search=преступление` | поиск (кириллица, без регистра) | `count=2` |
| 7 | `/api/books/?ordering=-publication_year` | сортировка | первая — 1934 г. |
| 8 | `/api/books/?author=3&ordering=pages&page_size=3` | фильтр + сортировка + страница вместе | `count=2`, по возрастанию страниц |
| 9 | `/api/authors/?limit=2&offset=1` | `LimitOffsetPagination` | `count=8`, 2 автора со 2-го |
| 10 | `/api/books/paged/?page=3` | свой пагинатор | `total_pages=9`, `current_page=3` |

Переснять скриншоты и примеры ответов (сервер должен быть запущен):

```bash
python manage.py runserver
python make_screenshots_55.py
```

## Челлендж: оптимизация запросов

`BookViewSet.queryset = Book.objects.select_related("author")` — автора
подгружаем сразу JOIN-ом, а не по одному на каждую книгу.

| Вариант | SQL-запросов на сериализацию 42 книг |
|---|---|
| `Book.objects.all()` | **43** (1 список + 42 запроса за автором) |
| `Book.objects.select_related("author")` | **1** |

Замер сделан через `django.test.utils.CaptureQueriesContext`.

## Запуск и проверка

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_books
python manage.py test books        # 17 тестов (в проекте всего 58 — все проходят)
python manage.py runserver         # затем открой любой URL из таблицы выше
```

Тесты `BooksFilterSearchPaginationTests` проверяют: пагинацию по 5, фильтр по
автору, оба диапазона, поиск, сортировку, комбинацию «фильтр + сортировка +
своя страница», `limit/offset` и поля `total_pages`/`current_page`.

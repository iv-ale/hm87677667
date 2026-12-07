from datetime import date

from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Author, Book


class BooksAdminTests(TestCase):
    """Проверки ДЗ: админка, inline, действия и группа «Библиотекари»."""

    @classmethod
    def setUpTestData(cls):
        cls.author = Author.objects.create(name='Пушкин', email='pushkin@example.com')
        cls.book = Book.objects.create(
            title='Евгений Онегин',
            publication_year=1833,
            pages=448,
            author=cls.author,
            status='available',
        )
        cls.admin_user = User.objects.create_superuser('root', 'root@example.com', 'pass')
        cls.librarian = User.objects.create_user(
            'librarian', 'librarian@example.com', 'librarian123', is_staff=True
        )
        cls.librarian.groups.set([])
        for codename in ('add_book', 'change_book', 'delete_book', 'view_book'):
            perm = Permission.objects.get(codename=codename, content_type__app_label='books')
            cls.librarian.user_permissions.add(perm)

    def test_book_list_columns_filters_search(self):
        """В списке книг есть колонки, фильтры и поиск."""
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('admin:books_book_changelist'))
        self.assertEqual(response.status_code, 200)
        for column in ('Заголовок', 'Автор', 'Год издания', 'Страниц', 'Статус'):
            self.assertContains(response, column)
        self.assertContains(response, 'status__exact')
        self.assertContains(response, 'name="q"')

    def test_author_page_has_book_inline(self):
        """На странице автора — таблица его книг (TabularInline)."""
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('admin:books_author_change', args=(self.author.pk,)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'books-group')
        self.assertContains(response, 'Евгений Онегин')

    def test_admin_actions_issue_and_write_off(self):
        """Действия «Выдать» и «Списать» меняют статус книги."""
        self.client.force_login(self.admin_user)
        url = reverse('admin:books_book_changelist')

        self.client.post(url, {'action': 'issue_books', '_selected_action': [self.book.pk]})
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, 'issued')
        self.assertFalse(self.book.in_stock)

        self.client.post(url, {'action': 'write_off_books', '_selected_action': [self.book.pk]})
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, 'written_off')

    def test_librarian_sees_only_books(self):
        """Сотрудник видит только книги, остальное — нет."""
        self.client.force_login(self.librarian)
        response = self.client.get(reverse('admin:index'))
        self.assertContains(response, 'Книги')
        self.assertNotContains(response, 'Пользователи')
        self.assertNotContains(response, 'Группы')

        # Страница автора и модели вне групп — 403 (нет прав).
        response = self.client.get(reverse('admin:books_author_changelist'))
        self.assertEqual(response.status_code, 403)

    def test_librarian_cannot_open_other_models(self):
        """Сотрудник не может открыть чужие разделы админки."""
        self.client.force_login(self.librarian)
        response = self.client.get(reverse('admin:auth_user_changelist'))
        self.assertEqual(response.status_code, 403)


class BooksAPITests(APITestCase):
    """3 теста APITestCase: создание, список, ошибка валидации."""

    def setUp(self):
        self.author = Author.objects.create(name='Пушкин', email='pushkin@example.com')
        self.url = '/api/books/'
        # Урок 56: запись в API требует JWT — логинимся в тесте.
        self.user = User.objects.create_user('reader', 'reader@example.com', 'reader123')
        self.client.force_authenticate(user=self.user)

    def test_create_book(self):
        """POST /api/books/ создаёт книгу (201)."""
        payload = {
            'title': 'Евгений Онегин',
            'publication_year': 1833,
            'pages': 448,
            'author': self.author.pk,
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Евгений Онегин')
        self.assertEqual(response.data['author_name'], 'Пушкин')
        self.assertTrue(Book.objects.filter(title='Евгений Онегин').exists())

    def test_book_list(self):
        """GET /api/books/ возвращает постраничный список книг."""
        Book.objects.create(
            title='Капитанская дочка', publication_year=1836, pages=416, author=self.author
        )
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Глобальная пагинация (PAGE_SIZE=5): {count, next, previous, results}.
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], 'Капитанская дочка')

    def test_validation_error(self):
        """Невалидный год и страницы — 400."""
        payload = {
            'title': 'Будущая книга',
            'publication_year': date.today().year + 1,
            'pages': 0,
            'author': self.author.pk,
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('publication_year', response.data)
        self.assertIn('pages', response.data)


class BooksFilterSearchPaginationTests(APITestCase):
    """Урок 55: пагинация, фильтры, диапазоны, поиск и сортировка."""

    def setUp(self):
        self.author = Author.objects.create(name='Достоевский')
        self.other = Author.objects.create(name='Пушкин')
        data = [
            ('Преступление и наказание', 1866, 608, self.author),
            ('Идиот', 1869, 640, self.author),
            ('Бесы', 1872, 576, self.author),
            ('Евгений Онегин', 1833, 448, self.other),
            ('Капитанская дочка', 1836, 416, self.other),
            ('Пиковая дама', 1834, 96, self.other),
        ]
        for title, year, pages, author in data:
            Book.objects.create(
                title=title, publication_year=year, pages=pages, author=author
            )
        self.url = '/api/books/'

    def test_pagination_by_five(self):
        """Список отдаёт по 5 объектов и метаданные count/next/previous."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 6)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNone(response.data['previous'])
        self.assertIsNotNone(response.data['next'])

        response = self.client.get(f'{self.url}?page=2')
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['previous'] is not None, True)

    def test_filter_by_author(self):
        """?author=<id> — только книги автора."""
        response = self.client.get(f'{self.url}?author={self.author.pk}')
        self.assertEqual(response.data['count'], 3)

    def test_range_filter_year(self):
        """?year_min=&year_max= — диапазон годов через NumberFilter."""
        response = self.client.get(f'{self.url}?year_min=1833&year_max=1836')
        titles = {b['title'] for b in response.data['results']}
        self.assertEqual(titles, {'Евгений Онегин', 'Капитанская дочка', 'Пиковая дама'})

    def test_range_filter_pages(self):
        """?pages_min=&pages_max= — диапазон по количеству страниц."""
        response = self.client.get(f'{self.url}?pages_min=500&pages_max=700')
        self.assertEqual(response.data['count'], 3)

    def test_search_by_title(self):
        """?search= — частичный поиск по названию и автору."""
        response = self.client.get(f'{self.url}?search=преступление')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['title'], 'Преступление и наказание')

        response = self.client.get(f'{self.url}?search=пушкин')
        self.assertEqual(response.data['count'], 3)

    def test_ordering(self):
        """?ordering=-publication_year — сортировка по году."""
        response = self.client.get(f'{self.url}?ordering=-publication_year')
        years = [b['publication_year'] for b in response.data['results']]
        self.assertEqual(years, sorted(years, reverse=True))

    def test_filters_and_pagination_together(self):
        """Фильтры и пагинация работают в одной комбинации."""
        response = self.client.get(
            f'{self.url}?author={self.author.pk}&ordering=pages&page_size=2'
        )
        self.assertEqual(response.data['count'], 3)
        self.assertEqual(len(response.data['results']), 2)
        pages = [b['pages'] for b in response.data['results']]
        self.assertEqual(pages, sorted(pages))

    def test_authors_limit_offset_pagination(self):
        """LimitOffsetPagination на /api/authors/: ?limit=&offset=."""
        response = self.client.get('/api/authors/?limit=1&offset=1')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(len(response.data['results']), 1)

    def test_custom_pagination_reports_total_pages(self):
        """Собственный пагинатор: total_pages и current_page в ответе."""
        response = self.client.get('/api/books/paged/?page=2&page_size=2')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 6)
        self.assertEqual(response.data['total_pages'], 3)
        self.assertEqual(response.data['current_page'], 2)
        self.assertEqual(len(response.data['results']), 2)

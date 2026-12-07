"""Урок 55 — проверка 10 URL API и скриншоты (запуск: python make_screenshots_55.py).

Требуется запущенный сервер:  python manage.py runserver
Скриншоты (browsable API, JSON в браузере) кладутся в screenshots/,
примеры ответов сохраняются в api_examples_55.md.
"""
import json
import shutil
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

BASE = 'http://127.0.0.1:8000'
SHOTS = Path('screenshots')
SHOTS.mkdir(exist_ok=True)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

# (файл скриншота, URL)
PAGES = [
    ('55-01-list-page1.png', '/api/books/'),
    ('55-02-list-page3.png', '/api/books/?page=3'),
    ('55-03-filter-author.png', '/api/books/?author=1'),
    ('55-04-filter-range.png', '/api/books/?year_min=1830&year_max=1900&ordering=pages'),
    ('55-05-search.png', '/api/books/?search=преступление'),
    ('55-06-ordering.png', '/api/books/?ordering=-publication_year&page_size=3'),
    ('55-07-authors-limit-offset.png', '/api/authors/?limit=2&offset=1'),
    ('55-08-books-paged.png', '/api/books/paged/?page=3'),
]

# (URL, что проверяем)
CHECKS = [
    ('/api/books/', 'пагинация по 5: count=42, results=5, previous=null'),
    ('/api/books/?page=3', 'третья страница, next/previous на месте'),
    ('/api/books/?author=1', 'фильтр по автору (DjangoFilterBackend)'),
    ('/api/books/?year_min=1830&year_max=1900', 'диапазон годов через NumberFilter'),
    ('/api/books/?pages_min=100&pages_max=300', 'диапазон по количеству страниц'),
    ('/api/books/?search=преступление', 'поиск без учёта регистра (кириллица)'),
    ('/api/books/?ordering=-publication_year', 'сортировка по году (убывание)'),
    ('/api/books/?author=3&ordering=pages&page_size=3', 'фильтр + сортировка + своя страница вместе'),
    ('/api/authors/?limit=2&offset=1', 'LimitOffsetPagination на /api/authors/'),
    ('/api/books/paged/?page=3', 'свой пагинатор: total_pages, current_page'),
]


def screenshot(url: str, out: Path) -> None:
    profile = Path(tempfile.mkdtemp(prefix='chrome-shot-'))
    subprocess.run([
        CHROME,
        '--headless=new',
        '--disable-gpu',
        '--hide-scrollbars',
        '--no-first-run',
        '--no-default-browser-check',
        f'--user-data-dir={profile}',
        '--force-device-scale-factor=1',
        '--window-size=1280,1800',
        f'--screenshot={out.resolve()}',
        BASE + url,
    ], check=True, capture_output=True, timeout=60)
    shutil.rmtree(profile, ignore_errors=True)
    print(f'  OK {out.name} — {out.stat().st_size} bytes')


def main() -> None:
    print('Скриншоты browsable API:')
    for name, url in PAGES:
        screenshot(url, SHOTS / name)

    lines = ['# Урок 55 — проверенные URL и примеры ответов', '']
    for url, note in CHECKS:
        # Кириллицу в query-параметрах кодируем в percent-encoding.
        target = BASE + urllib.parse.quote(url, safe='/?&=')
        with urllib.request.urlopen(target, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            status = resp.status

        count = data.get('count', len(data) if isinstance(data, list) else '-')
        results = data.get('results', data)
        shown = results[:2] if isinstance(results, list) else results
        lines += [
            f'## `{url}`',
            '',
            f'*HTTP {status}* — {note}; count={count}, в ответе '
            f'{len(results) if isinstance(results, list) else "-"} объект(ов) на странице.',
            '',
            '```json',
            json.dumps(
                {**{k: v for k, v in data.items() if k != 'results'},
                 'results': shown,
                 '_показаны первые 2 объекта из страницы': ''},
                ensure_ascii=False, indent=2,
            ),
            '```',
            '',
        ]
        print(f'  {url} -> {status}, count={count}')

    Path('api_examples_55.md').write_text('\n'.join(lines), encoding='utf-8')
    print('Готово: api_examples_55.md')


if __name__ == '__main__':
    main()

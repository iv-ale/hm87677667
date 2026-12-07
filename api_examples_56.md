# Урок 56 — JWT: проверенные запросы и примеры ответов

## POST /api/register/ — регистрация

*HTTP 201*, пароль в ответе нет (write_only).

```json
{
  "id": 3,
  "username": "jwt_student",
  "email": "jwt@student.ru"
}
```

## POST /api/token/ — пара токенов

*HTTP 200* — access (15 мин) + refresh (7 дней).

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpX...",
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpX..."
}
```

## POST /api/posts/ без токена

*HTTP 401* — {'detail': 'Учетные данные не были предоставлены.'}

## GET /api/posts/ без токена

*HTTP 200* — чтение открыто, count=0

## POST /api/posts/ с токеном

*HTTP 201* — owner автоматически: `jwt_student`

```json
{
  "id": 1,
  "title": "Мой пост",
  "content": "Текст поста",
  "owner": "jwt_student",
  "created_at": "2026-12-07T17:49:06.730493+05:00",
  "updated_at": "2026-12-07T17:49:06.730570+05:00"
}
```

## PATCH /api/posts/1/ чужим пользователем

*HTTP 403* — {'detail': 'У вас недостаточно прав для выполнения данного действия.'}

## PATCH /api/posts/1/ своим автором

*HTTP 200* — изменение прошло, owner `jwt_student`

```json
{
  "id": 1,
  "title": "Мой пост (обновлён)",
  "content": "Текст поста",
  "owner": "jwt_student",
  "created_at": "2026-12-07T17:49:06.730493+05:00",
  "updated_at": "2026-12-07T17:49:09.651248+05:00"
}
```

## GET /api/me/ с токеном

*HTTP 200* — {'id': 3, 'username': 'jwt_student', 'email': 'jwt@student.ru', 'date_joined': '2026-12-07T17:49:01.819105+05:00'}

## POST /api/logout/ — blacklist

*HTTP 200* — refresh добавлен в blacklist

## POST /api/token/refresh/ с тем же refresh

*HTTP 401* — {'detail': 'Токен занесен в черный список', 'code': 'token_not_valid'} (токен отозван)

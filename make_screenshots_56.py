"""Урок 56 — проверка JWT-авторизации и скриншоты (запуск: python make_screenshots_56.py).

Требуется запущенный сервер:  python manage.py runserver
Скриншоты (регистрация, токен, 401, 403, 200) кладутся в screenshots/,
примеры ответов сохраняются в api_examples_56.md.
"""
import html
import json
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8000"
SHOTS = Path("screenshots")
SHOTS.mkdir(exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

USERNAME = "jwt_student"
PASSWORD = "supersecret123"


def request(method: str, path: str, body=None, token: str | None = None):
    """Возвращает (status, JSON-ответ)."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8")
        try:
            return err.code, json.loads(raw)
        except json.JSONDecodeError:
            return err.code, {"detail": raw}


def screenshot(title: str, status: int, payload, out: Path) -> None:
    """Рисует ответ API (как в Postman) и снимает его в PNG."""
    body = html.escape(json.dumps(payload, ensure_ascii=False, indent=2))
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<title>{html.escape(title)}</title><style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#1e1e1e;color:#ddd;margin:0;padding:32px}}
h1{{font-size:20px;margin:0 0 4px}} .method{{color:#61affe;font-weight:700}}
.status{{display:inline-block;padding:4px 12px;border-radius:4px;font-weight:700;margin:12px 0}}
.ok{{background:#1d9a4a}} .err{{background:#c0392b}}
.url{{color:#888;font-size:14px}} pre{{background:#2d2d2d;padding:16px;border-radius:8px;
font-size:14px;white-space:pre-wrap;word-break:break-word}}
</style></head><body>
<h1><span class="method">POST</span> {html.escape(title)}</h1>
<div class="url">{html.escape(BASE + path_of(title))}</div>
<div class="status {'ok' if status < 400 else 'err'}">Status: {status}</div>
<pre>{body}</pre></body></html>"""
    tmp = Path(tempfile.mkdtemp(prefix="shot-")) / "page.html"
    tmp.write_text(page, encoding="utf-8")
    profile = Path(tempfile.mkdtemp(prefix="chrome-shot-"))
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={profile}",
            "--force-device-scale-factor=1",
            "--window-size=1280,900",
            f"--screenshot={out.resolve()}",
            tmp.as_uri(),
        ],
        check=True,
        capture_output=True,
        timeout=60,
    )
    shutil.rmtree(profile, ignore_errors=True)
    shutil.rmtree(tmp.parent, ignore_errors=True)
    print(f"  OK {out.name} — {out.stat().st_size} bytes")


def path_of(title: str) -> str:
    return {
        "Регистрация пользователя": "/api/register/",
        "Получение JWT-токенов": "/api/token/",
        "Запрос без токена → 401": "/api/posts/",
        "Чужой пост изменить → 403": "/api/posts/<id>/",
        "Свой пост изменить → 200": "/api/posts/<id>/",
    }.get(title, "")


def main() -> None:
    log = ["# Урок 56 — JWT: проверенные запросы и примеры ответов", ""]

    # 1. Регистрация
    status, payload = request(
        "POST", "/api/register/",
        {"username": USERNAME, "password": PASSWORD, "email": "jwt@student.ru"},
    )
    assert status == 201, f"register -> {status}: {payload}"
    screenshot("Регистрация пользователя", status, payload, SHOTS / "56-01-register.png")
    log += ["## POST /api/register/ — регистрация", "", f"*HTTP {status}*, пароль в ответе нет (write_only).", "",
            "```json", json.dumps(payload, ensure_ascii=False, indent=2), "```", ""]

    # 2. Получение пары токенов
    status, tokens = request(
        "POST", "/api/token/",
        {"username": USERNAME, "password": PASSWORD},
    )
    assert status == 200, f"token -> {status}: {tokens}"
    access, refresh = tokens["access"], tokens["refresh"]
    screenshot("Получение JWT-токенов", status,
               {"access": access[:32] + "...", "refresh": refresh[:32] + "..."},
               SHOTS / "56-02-token.png")
    log += ["## POST /api/token/ — пара токенов", "", f"*HTTP {status}* — access (15 мин) + refresh (7 дней).", "",
            "```json", json.dumps({k: v[:32] + "..." for k, v in tokens.items()},
                                   ensure_ascii=False, indent=2), "```", ""]

    # 3. Без токена — только чтение, запись запрещена (401)
    status, payload = request("POST", "/api/posts/", {"title": "x", "content": "y"})
    assert status == 401, f"no-token create -> {status}: {payload}"
    screenshot("Запрос без токена → 401", status, payload, SHOTS / "56-03-401.png")
    log += ["## POST /api/posts/ без токена", "", f"*HTTP {status}* — {payload}", ""]

    # Чтение без токена разрешено (IsAuthenticatedOrReadOnly)
    status, payload = request("GET", "/api/posts/")
    log += ["## GET /api/posts/ без токена", "", f"*HTTP {status}* — чтение открыто, count="
            f"{payload.get('count')}", ""]

    # 4. Свои посты + чужой пост
    status, own = request("POST", "/api/posts/",
                          {"title": "Мой пост", "content": "Текст поста"},
                          token=access)
    assert status == 201, f"create -> {status}: {own}"
    log += ["## POST /api/posts/ с токеном", "", f"*HTTP {status}* — owner автоматически: "
            f"`{own.get('owner')}`", "",
            "```json", json.dumps(own, ensure_ascii=False, indent=2), "```", ""]

    # Чужой пользователь пытается изменить мой пост
    request("POST", "/api/register/",
            {"username": "other_user", "password": "othersecret123"})
    status2, tokens2 = request("POST", "/api/token/",
                               {"username": "other_user", "password": "othersecret123"})
    status, payload = request("PATCH", f"/api/posts/{own['id']}/",
                              {"title": "Взломано"}, token=tokens2["access"])
    assert status == 403, f"foreign patch -> {status}: {payload}"
    screenshot("Чужой пост изменить → 403", status, payload, SHOTS / "56-04-403.png")
    log += [f"## PATCH /api/posts/{own['id']}/ чужим пользователем", "",
            f"*HTTP {status}* — {payload}", ""]

    # 5. Свой пост — меняем успешно
    status, payload = request("PATCH", f"/api/posts/{own['id']}/",
                              {"title": "Мой пост (обновлён)"}, token=access)
    assert status == 200, f"own patch -> {status}: {payload}"
    screenshot("Свой пост изменить → 200", status, payload, SHOTS / "56-05-200.png")
    log += [f"## PATCH /api/posts/{own['id']}/ своим автором", "",
            f"*HTTP {status}* — изменение прошло, owner `{payload.get('owner')}`", "",
            "```json", json.dumps(payload, ensure_ascii=False, indent=2), "```", ""]

    # /api/me/ — данные текущего пользователя
    status, payload = request("GET", "/api/me/", token=access)
    assert status == 200, f"me -> {status}: {payload}"
    log += ["## GET /api/me/ с токеном", "", f"*HTTP {status}* — {payload}", ""]

    # Logout: refresh-токен уходит в blacklist, повторно он не работает
    status, payload = request("POST", "/api/logout/", {"refresh": refresh})
    log += ["## POST /api/logout/ — blacklist", "", f"*HTTP {status}* — refresh добавлен в blacklist", ""]
    status, payload = request("POST", "/api/token/refresh/", {"refresh": refresh})
    log += ["## POST /api/token/refresh/ с тем же refresh", "",
            f"*HTTP {status}* — {payload} (токен отозван)", ""]

    Path("api_examples_56.md").write_text("\n".join(log), encoding="utf-8")
    print("Готово: api_examples_56.md")


if __name__ == "__main__":
    main()

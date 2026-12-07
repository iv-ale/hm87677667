"""Проверка: обычный пользователь НЕ может удалить чужой пост (ожидается 403)."""
import json
import os
import urllib.error
import urllib.request

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django  # noqa: E402

django.setup()

BASE = "http://127.0.0.1:8000"


def req(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        return e.code, json.loads(raw) if raw else None


st, t_mod = req("POST", "/api/token/", {"username": "mod_user", "password": "modsecret123"})
st, t_plain = req("POST", "/api/token/", {"username": "jwt_student", "password": "supersecret123"})

# Пост модератора
st, foreign = req("POST", "/api/posts/", {"title": "Пост модератора", "content": "x"},
                  token=t_mod["access"])
print("post by mod_user:", st, foreign.get("owner"))

# Обычный пользователь пытается удалить чужой пост
st, res = req("DELETE", f"/api/posts/{foreign['id']}/", token=t_plain["access"])
print("ordinary delete FOREIGN post ->", st, res)

# Обычный пользователь пытается изменить чужой пост
st, res = req("PATCH", f"/api/posts/{foreign['id']}/", {"title": "x"},
              token=t_plain["access"])
print("ordinary patch FOREIGN post ->", st, res)

# Владелец удаляет свой пост
st, res = req("DELETE", f"/api/posts/{foreign['id']}/", token=t_mod["access"])
print("owner delete OWN post ->", st, res)

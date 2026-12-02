"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Все маршруты приложения shop подключены от корня сайта.
    path("", include("shop.urls")),
    # Маршруты приложения articles (урок 49): /articles/, /category/<slug>/.
    path("", include("articles.urls")),
    # API списка задач To-Do (DRF): /api/tasks/.
    path("api/", include("todo.urls")),
    # CRUD API библиотеки (DRF): /api/authors/, /api/books/.
    path("api/", include("books.urls")),
]

# Раздача загруженных файлов (media/) при запуске на встроенном сервере
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

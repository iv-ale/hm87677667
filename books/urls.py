from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AuthorAPIView, AuthorViewSet, BookViewSet

router = DefaultRouter()
router.register("authors", AuthorViewSet)
router.register("books", BookViewSet)

urlpatterns = [
    # Челлендж: ручная реализация CRUD через APIView.
    path("authors-manual/", AuthorAPIView.as_view()),
    path("authors-manual/<int:pk>/", AuthorAPIView.as_view()),
    path("", include(router.urls)),
]

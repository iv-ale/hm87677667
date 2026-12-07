from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenBlacklistView,
    TokenObtainPairView,
    TokenRefreshView,
)

from posts.views import MeView, PostViewSet, RegisterView

router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")

urlpatterns = [
    # Регистрация и данные текущего пользователя
    path("register/", RegisterView.as_view(), name="api-register"),
    path("me/", MeView.as_view(), name="api-me"),
    # JWT: получение пары токенов, обновление access, logout (blacklist)
    path("token/", TokenObtainPairView.as_view(), name="api-token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="api-token-refresh"),
    path("logout/", TokenBlacklistView.as_view(), name="api-logout"),
    path("", include(router.urls)),
]

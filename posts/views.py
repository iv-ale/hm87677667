from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from posts.models import Post
from posts.permissions import IsOwnerOrReadOnly
from posts.serializers import MeSerializer, PostSerializer, RegisterSerializer


class RegisterView(generics.CreateAPIView):
    """POST /api/register/ — регистрация нового пользователя."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    """GET /api/me/ — данные текущего пользователя (нужен access-токен)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(MeSerializer(request.user).data)


class PostViewSet(viewsets.ModelViewSet):
    """CRUD постов: без токена только чтение, с токеном — запись.

    owner заполняется автоматически, изменять/удалять может только автор,
    модератор может удалять любые посты.
    """

    queryset = Post.objects.select_related("owner")
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

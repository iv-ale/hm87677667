from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOwnerOrReadOnly(BasePermission):
    """Читать может любой авторизованный, менять/удалять — только автор.

    Модератор (группа Django "moderator") может удалять любые посты (уровень 3).
    """

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if obj.owner_id == user.id:
            return True
        # Модератор: полные права на запись к чужим постам.
        return user.groups.filter(name="moderator").exists() or user.is_staff

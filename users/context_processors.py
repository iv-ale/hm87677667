from .models import Profile


def user_profile(request):
    """Добавляет профиль текущего пользователя в контекст шаблонов.

    Нужен, чтобы показывать аватарку в меню сайта на любой странице.
    """
    profile = None
    if request.user.is_authenticated:
        profile, _ = Profile.objects.get_or_create(user=request.user)
    return {"profile": profile}

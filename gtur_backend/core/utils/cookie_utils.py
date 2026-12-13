from django.conf import settings

# Cobre as duas rotas que precisam do refresh token: token/refresh/ e logout/
REFRESH_COOKIE_PATH = "/api/auth/"


def set_auth_cookies(response, refresh):
    jwt = settings.SIMPLE_JWT
    secure = jwt.get("AUTH_COOKIE_SECURE", False)
    samesite = jwt.get("AUTH_COOKIE_SAMESITE", "Lax")

    response.set_cookie(
        key="access_token",
        value=str(refresh.access_token),
        max_age=int(jwt["ACCESS_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=secure,
        samesite=samesite,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=str(refresh),
        max_age=int(jwt["REFRESH_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=secure,
        samesite=samesite,
        path=REFRESH_COOKIE_PATH,
    )
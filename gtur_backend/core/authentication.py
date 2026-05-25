from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from drf_spectacular.extensions import OpenApiAuthenticationExtension


class CookieJWTAuthentication(JWTAuthentication):
    """Lê o access token do cookie HttpOnly em vez do header Authorization."""

    def authenticate(self, request):
        jwt_settings = getattr(settings, "SIMPLE_JWT", {})
        cookie_name = jwt_settings.get("AUTH_COOKIE", "access_token")

        raw_token = request.COOKIES.get(cookie_name)

        if raw_token is None:
            return None

        try:
            validated_token = self.get_validated_token(raw_token)
            return self.get_user(validated_token), validated_token
        except (InvalidToken, AuthenticationFailed):
            return None


class CookieJWTAuthenticationExtension(OpenApiAuthenticationExtension):
    target_class = "core.authentication.CookieJWTAuthentication"
    name = "CookieJWT"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "cookie",
            "name": "access_token",
            "description": "Token JWT armazenado em cookie HttpOnly.",
        }
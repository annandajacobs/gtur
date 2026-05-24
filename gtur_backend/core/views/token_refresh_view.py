from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from core.utils.cookie_utils import set_auth_cookies


class TokenRefreshCookieView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Renovação de token de acesso",
        description="Lê o refresh token do cookie HttpOnly e retorna um novo access token via cookie.",
        request=None,
        responses={
            200: OpenApiResponse(description="Token renovado com sucesso"),
            401: OpenApiResponse(description="Refresh token ausente, inválido ou expirado"),
        },
    )
    def post(self, request):
        raw_refresh = request.COOKIES.get("refresh_token")
        if not raw_refresh:
            return Response({"detail": "Refresh token não encontrado."}, status=401)

        try:
            refresh = RefreshToken(raw_refresh)
            response = Response({"detail": "Token renovado."})
            set_auth_cookies(response, refresh)
            return response
        except TokenError as e:
            return Response({"detail": str(e)}, status=401)
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


@extend_schema(
    summary="Logout do usuário",
    description="Invalida o refresh token (lido do cookie HttpOnly) e apaga os cookies de autenticação.",
    responses={
        205: OpenApiResponse(description="Logout realizado com sucesso"),
        400: OpenApiResponse(description="Token inválido ou não encontrado"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    raw_refresh = request.COOKIES.get("refresh_token")

    if not raw_refresh:
        return Response(
            {"detail": "Refresh token não encontrado."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        token = RefreshToken(raw_refresh)
        token.blacklist()
    except Exception:
        return Response(
            {"detail": "Token inválido ou expirado."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    response = Response(
        {"message": "Logout realizado com sucesso."},
        status=status.HTTP_205_RESET_CONTENT,
    )
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return response
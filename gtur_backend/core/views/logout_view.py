from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.logout_serializer import LogoutSerializer


@extend_schema(
    summary="Logout do usuário",
    description="Invalida o refresh token do usuário.",
    request=LogoutSerializer,
    responses={
        205: OpenApiResponse(description="Logout realizado com sucesso"),
        400: OpenApiResponse(description="Token inválido"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    serializer = LogoutSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        refresh_token = serializer.validated_data["refresh"]
        token = RefreshToken(refresh_token)
        token.blacklist()
    except Exception:
        return Response(
            {"detail": "Token inválido ou expirado."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {"message": "Logout realizado com sucesso."},
        status=status.HTTP_205_RESET_CONTENT,
    )
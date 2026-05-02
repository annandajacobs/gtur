from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.login_serializer import (
    LoginUsuarioSerializer,
    LoginUsuarioResponseSerializer,
    UsuarioLoginResponseSerializer,
)


@extend_schema(
    summary="Login de usuário",
    description="Autentica o usuário por e-mail e senha e retorna tokens JWT.",
    request=LoginUsuarioSerializer,
    responses={
        200: LoginUsuarioResponseSerializer,
        400: OpenApiResponse(description="Erro de validação"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginUsuarioSerializer(
        data=request.data,
        context={"request": request},
    )
    serializer.is_valid(raise_exception=True)

    usuario = serializer.validated_data["usuario"]
    refresh = RefreshToken.for_user(usuario)

    response_serializer = LoginUsuarioResponseSerializer(
        {
            "message": "Login realizado com sucesso.",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "usuario": UsuarioLoginResponseSerializer(usuario).data,
        }
    )

    return Response(
        response_serializer.data,
        status=status.HTTP_200_OK,
    )
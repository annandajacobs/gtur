from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.login_serializer import (
    LoginUsuarioSerializer,
    LoginUsuarioResponseSerializer,
)
from core.serializers.usuario_serializer import UsuarioSerializer


@extend_schema(
    summary="Login de usuário",
    description="Autentica o usuário por e-mail e senha e retorna tokens JWT em cookies HttpOnly.",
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

    response_data = {
        "message": "Login realizado com sucesso.",
        "usuario": UsuarioSerializer(usuario).data,
    }

    response = Response(response_data, status=status.HTTP_200_OK)

    jwt_settings = getattr(settings, "SIMPLE_JWT", {})
    cookie_secure = jwt_settings.get("AUTH_COOKIE_SECURE", False)
    cookie_samesite = jwt_settings.get("AUTH_COOKIE_SAMESITE", "Lax")

    # Injeta o token de acesso no cookie HttpOnly do navegador
    response.set_cookie(
        key=jwt_settings.get("AUTH_COOKIE", "access_token"),
        value=str(refresh.access_token),
        expires=jwt_settings.get("ACCESS_TOKEN_LIFETIME"),
        httponly=True,
        secure=cookie_secure,
        samesite=cookie_samesite,
    )

    # Injeta o token de atualização no cookie HttpOnly do navegador
    response.set_cookie(
        key=jwt_settings.get("AUTH_COOKIE_REFRESH", "refresh_token"),
        value=str(refresh),
        expires=jwt_settings.get("REFRESH_TOKEN_LIFETIME"),
        httponly=True,
        secure=cookie_secure,
        samesite=cookie_samesite,
    )

    return response
from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.cadastro_usuario_serializer import (
    CadastroUsuarioSerializer,
    CadastroUsuarioResponseSerializer,
)
from core.utils.limites import LimiteCadastro


@extend_schema(
    summary="Cadastro de usuário",
    description="Cria um novo usuário e retorna tokens JWT em cookies HttpOnly.",
    request=CadastroUsuarioSerializer,
    responses={
        201: CadastroUsuarioResponseSerializer,
        400: OpenApiResponse(description="Erro de validação"),
        429: OpenApiResponse(description="Muitos cadastros deste IP"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LimiteCadastro])
def cadastro_usuario_view(request):
    serializer = CadastroUsuarioSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    usuario = serializer.save()
    refresh = RefreshToken.for_user(usuario)

    response_data = {
        "message": "Usuário cadastrado com sucesso.",
        "usuario": CadastroUsuarioSerializer(usuario).data,
    }

    response = Response(response_data, status=status.HTTP_201_CREATED)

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
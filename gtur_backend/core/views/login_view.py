from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.login_serializer import (
    LoginUsuarioSerializer,
    LoginUsuarioResponseSerializer,
)
from core.serializers.usuario_serializer import UsuarioSerializer
from core.utils.cookie_utils import set_auth_cookies
from core.utils.limites import (
    LimiteLogin,
    conta_bloqueada,
    limpar_falhas,
    minutos_de_bloqueio,
    registrar_falha,
)


@extend_schema(
    summary="Login de usuário",
    description="Autentica o usuário por e-mail e senha e retorna tokens JWT em cookies HttpOnly.",
    request=LoginUsuarioSerializer,
    responses={
        200: LoginUsuarioResponseSerializer,
        400: OpenApiResponse(description="Erro de validação"),
        429: OpenApiResponse(description="Muitas tentativas deste IP ou para esta conta"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LimiteLogin])
def login_view(request):
    email = request.data.get("email")
    email = email if isinstance(email, str) else ""

    # Vale para e-mails cadastrados ou não, para a resposta não revelar quais existem.
    # Com a conta bloqueada, nem a senha certa entra até o bloqueio passar.
    if conta_bloqueada(email):
        return Response(
            {"detail": f"Muitas tentativas de login para este e-mail. "
                       f"Tente de novo em {minutos_de_bloqueio()} minutos ou recupere sua senha."},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    serializer = LoginUsuarioSerializer(
        data=request.data,
        context={"request": request},
    )
    try:
        serializer.is_valid(raise_exception=True)
    except ValidationError:
        registrar_falha(email)
        raise

    limpar_falhas(email)
    usuario = serializer.validated_data["usuario"]
    refresh = RefreshToken.for_user(usuario)

    response = Response(
        {
            "message": "Login realizado com sucesso.",
            "usuario": UsuarioSerializer(usuario).data,
        },
        status=status.HTTP_200_OK,
    )
    set_auth_cookies(response, refresh)
    return response
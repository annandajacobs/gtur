from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.serializers.cadastro_usuario_serializer import (
    CadastroUsuarioSerializer,
    CadastroUsuarioResponseSerializer,
    UsuarioCadastroResponseSerializer,
)


@extend_schema(
    summary="Cadastro de usuário",
    description="Cria um novo usuário e retorna tokens JWT.",
    request=CadastroUsuarioSerializer,
    responses={
        201: CadastroUsuarioResponseSerializer,
        400: OpenApiResponse(description="Erro de validação"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def cadastro_usuario_view(request):
    serializer = CadastroUsuarioSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    usuario = serializer.save()
    refresh = RefreshToken.for_user(usuario)

    response_serializer = CadastroUsuarioResponseSerializer(
        {
            "message": "Usuário cadastrado com sucesso.",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "usuario": UsuarioCadastroResponseSerializer(usuario).data,
        }
    )

    return Response(
        response_serializer.data,
        status=status.HTTP_201_CREATED,
    )
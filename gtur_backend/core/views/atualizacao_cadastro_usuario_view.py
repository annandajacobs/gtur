from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.serializers.atualizacao_cadastro_usuario_serializer import (
    AtualizacaoCadastroUsuarioSerializer,
    AtualizacaoCadastroUsuarioResponseSerializer,
    UsuarioAtualizacaoResponseSerializer,
)


@extend_schema(
    summary="Atualização de cadastro do usuário autenticado",
    description="Atualiza os dados básicos do usuário autenticado.",
    request=AtualizacaoCadastroUsuarioSerializer,
    responses={
        200: AtualizacaoCadastroUsuarioResponseSerializer,
        400: OpenApiResponse(description="Erro de validação"),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def atualizacao_cadastro_usuario_view(request):
    serializer = AtualizacaoCadastroUsuarioSerializer(
        request.user,
        data=request.data,
        partial=True,
    )
    serializer.is_valid(raise_exception=True)

    usuario = serializer.save()

    response_serializer = AtualizacaoCadastroUsuarioResponseSerializer(
        {
            "message": "Cadastro atualizado com sucesso.",
            "usuario": UsuarioAtualizacaoResponseSerializer(usuario).data,
        }
    )

    return Response(
        response_serializer.data,
        status=status.HTTP_200_OK,
    )
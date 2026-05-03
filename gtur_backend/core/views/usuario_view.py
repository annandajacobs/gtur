from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from core.serializers.usuario_serializer import UsuarioSerializer


@extend_schema(
    summary="Dados do usuário autenticado",
    description="Retorna os dados do usuário atualmente autenticado.",
    responses={
        200: UsuarioSerializer,
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dados_usuario_view(request):
    return Response(
        UsuarioSerializer(request.user).data,
        status=status.HTTP_200_OK
    )
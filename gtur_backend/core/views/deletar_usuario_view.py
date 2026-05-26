from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

@extend_schema(
    summary="Exclusão da conta do usuário autenticado",
    description="Deleta permanentemente a conta do usuário logado.",
    responses={
        204: OpenApiResponse(description="Conta deletada com sucesso"),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def deletar_usuario_view(request):
    request.user.delete()
    return Response(
        {"message": "Conta deletada com sucesso."},
        status=status.HTTP_204_NO_CONTENT
    )
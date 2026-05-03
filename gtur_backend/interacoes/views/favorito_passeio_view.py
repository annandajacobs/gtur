from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from turismo.models import Passeio
from interacoes.models import FavoritoPasseio
from interacoes.serializers.favorito_passeio_serializer import FavoritoPasseioSerializer


@extend_schema(
    tags=["favoritos"],
    summary="Listar passeios favoritos",
    description="Retorna todos os passeios favoritados pelo usuário autenticado.",
    responses={
        200: FavoritoPasseioSerializer(many=True),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def listar_favoritos_passeio_view(request):
    favoritos = (
        FavoritoPasseio.objects
        .filter(usuario=request.user)
        .select_related("passeio", "passeio__categoria", "passeio__lugar", "passeio__lugar__categoria")
        .prefetch_related("passeio__fotos")
    )

    serializer = FavoritoPasseioSerializer(favoritos, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["favoritos"],
    summary="Favoritar passeio",
    description="Adiciona um passeio aos favoritos do usuário autenticado.",
    request=None,
    responses={
        201: OpenApiResponse(description="Passeio favoritado com sucesso"),
        200: OpenApiResponse(description="Passeio já está favoritado"),
        401: OpenApiResponse(description="Não autenticado"),
        404: OpenApiResponse(description="Passeio não encontrado"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def favoritar_passeio_view(request, passeio_id):
    try:
        passeio = Passeio.objects.get(pk=passeio_id)
    except Passeio.DoesNotExist:
        return Response(
            {"detail": "Passeio não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    _, criado = FavoritoPasseio.objects.get_or_create(
        usuario=request.user,
        passeio=passeio,
    )

    if criado:
        return Response(
            {"detail": "Passeio favoritado com sucesso."},
            status=status.HTTP_201_CREATED,
        )

    return Response(
        {"detail": "Passeio já favoritado."},
        status=status.HTTP_200_OK,
    )


@extend_schema(
    tags=["favoritos"],
    summary="Desfavoritar passeio",
    description="Remove um passeio dos favoritos do usuário autenticado.",
    request=None,
    responses={
        204: OpenApiResponse(description="Passeio removido dos favoritos"),
        401: OpenApiResponse(description="Não autenticado"),
        404: OpenApiResponse(description="Favorito não encontrado"),
    },
)
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def desfavoritar_passeio_view(request, passeio_id):
    try:
        favorito = FavoritoPasseio.objects.get(
            usuario=request.user,
            passeio_id=passeio_id,
        )
    except FavoritoPasseio.DoesNotExist:
        return Response(
            {"detail": "Favorito não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    favorito.delete()

    return Response(status=status.HTTP_204_NO_CONTENT)
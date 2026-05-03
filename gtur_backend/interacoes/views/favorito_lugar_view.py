from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from turismo.models import Lugar
from interacoes.models import FavoritoLugar
from interacoes.serializers.favorito_lugar_serializer import FavoritoLugarSerializer


@extend_schema(
    tags=["favoritos"],
    summary="Listar lugares favoritos",
    description="Retorna todos os lugares favoritados pelo usuário autenticado.",
    responses={
        200: FavoritoLugarSerializer(many=True),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def listar_favoritos_lugar_view(request):
    favoritos = (
        FavoritoLugar.objects
        .filter(usuario=request.user)
        .select_related("lugar", "lugar__categoria")
        .prefetch_related("lugar__fotos")
    )

    serializer = FavoritoLugarSerializer(favoritos, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["favoritos"],
    summary="Favoritar lugar",
    description="Adiciona um lugar aos favoritos do usuário autenticado.",
    request=None,
    responses={
        201: OpenApiResponse(description="Lugar favoritado com sucesso"),
        200: OpenApiResponse(description="Lugar já está favoritado"),
        401: OpenApiResponse(description="Não autenticado"),
        404: OpenApiResponse(description="Lugar não encontrado"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def favoritar_lugar_view(request, lugar_id):
    try:
        lugar = Lugar.objects.get(pk=lugar_id)
    except Lugar.DoesNotExist:
        return Response(
            {"detail": "Lugar não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    _, criado = FavoritoLugar.objects.get_or_create(
        usuario=request.user,
        lugar=lugar,
    )

    if criado:
        return Response(
            {"detail": "Lugar favoritado com sucesso."},
            status=status.HTTP_201_CREATED,
        )

    return Response(
        {"detail": "Lugar já favoritado."},
        status=status.HTTP_200_OK,
    )


@extend_schema(
    tags=["favoritos"],
    summary="Desfavoritar lugar",
    description="Remove um lugar dos favoritos do usuário autenticado.",
    request=None,
    responses={
        204: OpenApiResponse(description="Lugar removido dos favoritos"),
        401: OpenApiResponse(description="Não autenticado"),
        404: OpenApiResponse(description="Favorito não encontrado"),
    },
)
@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def desfavoritar_lugar_view(request, lugar_id):
    try:
        favorito = FavoritoLugar.objects.get(
            usuario=request.user,
            lugar_id=lugar_id,
        )
    except FavoritoLugar.DoesNotExist:
        return Response(
            {"detail": "Favorito não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    favorito.delete()

    return Response(status=status.HTTP_204_NO_CONTENT)
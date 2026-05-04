from django.db.models import Count

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from turismo.models import Passeio
from turismo.serializers.passeio_serializer import PasseioSerializer


@extend_schema(
    tags=["passeios"],
    summary="Listar passeios",
    description="Retorna todos os passeios ativos.",
    responses={200: PasseioSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_passeios_view(request):
    passeios = (
        Passeio.objects
        .filter(ativo=True)
        .select_related("categoria", "lugar", "lugar__categoria")
        .prefetch_related(
            "fotos",
            "promocoes_vinculadas__promocao",
        )
        .annotate(total_favoritos=Count("favoritado_por"))
    )

    serializer = PasseioSerializer(passeios, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["passeios"],
    summary="Buscar passeio por ID",
    description="Retorna os dados de um passeio específico pelo ID.",
    responses={
        200: PasseioSerializer,
        404: OpenApiResponse(description="Passeio não encontrado"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def buscar_passeio_por_id_view(request, passeio_id):
    try:
        passeio = (
            Passeio.objects
            .filter(pk=passeio_id, ativo=True)
            .select_related("categoria", "lugar", "lugar__categoria")
            .prefetch_related(
                "fotos",
                "promocoes_vinculadas__promocao",
            )
            .annotate(total_favoritos=Count("favoritado_por"))
            .get()
        )
    except Passeio.DoesNotExist:
        return Response(
            {"detail": "Passeio não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = PasseioSerializer(passeio)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["passeios"],
    summary="Filtrar passeios por categoria",
    description="Retorna todos os passeios ativos de uma categoria específica.",
    parameters=[
        OpenApiParameter(
            name="categoria_id",
            description="ID da categoria",
            required=True,
            type=int,
            location=OpenApiParameter.PATH,
        )
    ],
    responses={200: PasseioSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_passeios_por_categoria_view(request, categoria_id):
    passeios = (
        Passeio.objects
        .filter(ativo=True, categoria_id=categoria_id)
        .select_related("categoria", "lugar", "lugar__categoria")
        .prefetch_related(
            "fotos",
            "promocoes_vinculadas__promocao",
        )
        .annotate(total_favoritos=Count("favoritado_por"))
    )

    serializer = PasseioSerializer(passeios, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
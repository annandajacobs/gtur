from django.db.models import Count

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from turismo.models import Categoria, Lugar
from turismo.serializers.lugar_serializer import LugarSerializer


@extend_schema(
    tags=["lugares"],
    summary="Listar lugares",
    description="Retorna todos os lugares com categoria e fotos.",
    responses={200: LugarSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_lugares_view(request):
    lugares = (
        Lugar.objects
        .select_related("categoria")
        .prefetch_related("fotos")
        .annotate(total_favoritos=Count("favoritado_por"))
    )

    serializer = LugarSerializer(lugares, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["lugares"],
    summary="Filtrar lugares por categoria",
    description="Retorna todos os lugares vinculados a uma categoria específica.",
    parameters=[
        OpenApiParameter(
            name="categoria_id",
            description="ID da categoria",
            required=True,
            type=int,
            location=OpenApiParameter.PATH,
        )
    ],
    responses={
        200: LugarSerializer(many=True),
        404: OpenApiResponse(description="Categoria não encontrada"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_lugares_por_categoria_view(request, categoria_id):
    try:
        categoria = Categoria.objects.get(pk=categoria_id)
    except Categoria.DoesNotExist:
        return Response(
            {"detail": "Categoria não encontrada."},
            status=status.HTTP_404_NOT_FOUND,
        )

    lugares = (
        Lugar.objects
        .filter(categoria=categoria)
        .select_related("categoria")
        .annotate(total_favoritos=Count("favoritado_por"))
        .prefetch_related("fotos")
    )

    serializer = LugarSerializer(lugares, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["lugares"],
    summary="Buscar lugar por ID",
    description="Retorna os dados de um lugar específico pelo ID.",
    responses={
        200: LugarSerializer,
        404: OpenApiResponse(description="Lugar não encontrado"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def buscar_lugar_por_id_view(request, lugar_id):
    try:
        lugar = (
            Lugar.objects
            .select_related("categoria")
            .prefetch_related("fotos", "passeios")
            .annotate(total_favoritos=Count("favoritado_por"))
            .get(pk=lugar_id)
        )
    except Lugar.DoesNotExist:
        return Response(
            {"detail": "Lugar não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = LugarSerializer(lugar)
    return Response(serializer.data, status=status.HTTP_200_OK)
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from turismo.models import Combo
from turismo.serializers.combo_serializer import ComboSerializer


def get_combos_queryset():
    return (
        Combo.objects
        .filter(ativo=True)
        .prefetch_related(
            "passeios",
            "passeios__categoria",
            "passeios__lugar",
            "passeios__lugar__categoria",
            "passeios__fotos",
            "passeios__promocoes_vinculadas__promocao",
            "promocoes_vinculadas__promocao",
        )
    )


@extend_schema(
    tags=["combos"],
    summary="Listar combos",
    description="Retorna todos os combos ativos com seus passeios.",
    responses={200: ComboSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_combos_view(request):
    combos = get_combos_queryset()

    serializer = ComboSerializer(combos, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["combos"],
    summary="Buscar combo por ID",
    description="Retorna os dados de um combo específico pelo ID com seus passeios.",
    responses={
        200: ComboSerializer,
        404: OpenApiResponse(description="Combo não encontrado"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def buscar_combo_por_id_view(request, combo_id):
    try:
        combo = get_combos_queryset().get(pk=combo_id)
    except Combo.DoesNotExist:
        return Response(
            {"detail": "Combo não encontrado."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = ComboSerializer(combo)
    return Response(serializer.data, status=status.HTTP_200_OK)
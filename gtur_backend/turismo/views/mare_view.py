from datetime import date

from django.conf import settings
from django.utils import timezone
from drf_spectacular.utils import OpenApiExample, OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from turismo.serializers.mare_serializer import MaresDoDiaSerializer
from turismo.services.mare_service import ErroServicoMare, mares_do_dia


@extend_schema(
    tags=["mare"],
    summary="Consultar tábua de maré",
    description=(
        "Retorna as marés altas e baixas de um dia no Porto de Maceió. "
        "Os dados são da Marinha (DHN) e ficam guardados no banco."
    ),
    parameters=[
        OpenApiParameter(
            name="data",
            description="Dia no formato AAAA-MM-DD. Padrão: hoje.",
            required=False,
            type=str,
        ),
    ],
    responses={
        200: OpenApiResponse(
            response=MaresDoDiaSerializer,
            description="Marés do dia",
            examples=[
                OpenApiExample(
                    name="Exemplo de resposta",
                    response_only=True,
                    value={
                        "porto": "al01",
                        "data": "2026-12-13",
                        "mares": [
                            {"hora": "06:04", "altura": 1.67, "tipo": "alta"},
                            {"hora": "12:02", "altura": 0.51, "tipo": "baixa"},
                            {"hora": "18:14", "altura": 1.75, "tipo": "alta"},
                        ],
                    },
                )
            ],
        ),
        400: OpenApiResponse(description="Data inválida"),
        404: OpenApiResponse(description="Não há tábua de maré para esta data"),
        503: OpenApiResponse(description="Tábua não importada e API de marés indisponível"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def buscar_info_mare(request):
    texto = request.query_params.get("data")
    if texto:
        try:
            dia = date.fromisoformat(texto)
        except ValueError:
            return Response(
                {"detail": "Data inválida. Use o formato AAAA-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )
    else:
        dia = timezone.localdate()

    porto = settings.MARE_PORTO_PADRAO

    try:
        mares = mares_do_dia(dia, porto)
    except ErroServicoMare:
        return Response(
            {"detail": "Tábua de maré indisponível no momento."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    if not mares:
        return Response(
            {"detail": "Não há tábua de maré para esta data."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = MaresDoDiaSerializer({"porto": porto, "data": dia, "mares": mares})
    return Response(serializer.data, status=status.HTTP_200_OK)

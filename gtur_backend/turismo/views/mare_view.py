from datetime import date
import requests as http_requests

from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
    OpenApiResponse,
    OpenApiExample,
    inline_serializer,
)
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


EXEMPLO_RESPOSTA_MARE = {
    "data": [
        {
            "id": 58,
            "id_harbor_state": "al01",
            "year": 2026,
            "harbor_name": "PORTO DE MACEIÓ (ESTADO DE ALAGOAS)",
            "state": "al",
            "timezone": "UTC -03.0",
            "card": "921",
            "data_collection_institution": "DHN",
            "mean_level": 1.159999966621399,
            "months": [
                {
                    "month_name": "Maio",
                    "month": 5,
                    "days": [
                        {
                            "weekday_name": "domingo",
                            "day": 3,
                            "hours": [
                                {"hour": "04:19:00", "level": 2.08},
                                {"hour": "10:38:00", "level": 0.38},
                                {"hour": "16:51:00", "level": 1.99},
                                {"hour": "22:49:00", "level": 0.5},
                            ],
                        }
                    ],
                }
            ],
        }
    ],
    "total": 1,
}


@extend_schema(
    tags=["mare"],
    summary="Consultar tábua de maré",
    description="Retorna informações da maré com base na latitude, longitude e estado.",
    parameters=[
        OpenApiParameter(name="lat", description="Latitude", required=True, type=float),
        OpenApiParameter(name="lon", description="Longitude", required=True, type=float),
        OpenApiParameter(name="estado", description="Sigla do estado (ex: AL)", required=True, type=str),
    ],
    responses={
        200: OpenApiResponse(
            response=inline_serializer(
                name="MareResponseSerializer",
                fields={
                    "data": serializers.ListField(),
                    "total": serializers.IntegerField(),
                },
            ),
            description="Dados da maré retornados com sucesso",
            examples=[
                OpenApiExample(
                    name="Exemplo de resposta",
                    summary="Resposta real da API de maré",
                    value=EXEMPLO_RESPOSTA_MARE,
                    response_only=True,
                )
            ],
        ),
        400: OpenApiResponse(description="Parâmetros inválidos"),
        502: OpenApiResponse(description="Erro ao consultar serviço de maré"),
        504: OpenApiResponse(description="Tempo de resposta da API de maré excedido"),
        500: OpenApiResponse(description="Erro interno ao consultar maré"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def buscar_info_mare(request):
    lat = request.query_params.get("lat")
    lon = request.query_params.get("lon")
    estado = request.query_params.get("estado")

    if not lat or not lon or not estado:
        return Response(
            {"detail": "Parâmetros 'lat', 'lon' e 'estado' são obrigatórios."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        lat = float(lat)
        lon = float(lon)
    except ValueError:
        return Response(
            {"detail": "Latitude e longitude devem ser números válidos."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    hoje = date.today()

    url = (
        f"https://tabuamare.devtu.qzz.io/api/v1/geo-tabua-mare/"
        f"[{lat},{lon}]/{estado.upper()}/{hoje.month}/[{hoje.day}]"
    )

    try:
        response = http_requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json",
            },
            timeout=7,
        )

        if response.status_code != 200:
            return Response(
                {"detail": "Erro ao consultar serviço de maré."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(response.json(), status=status.HTTP_200_OK)

    except http_requests.exceptions.Timeout:
        return Response(
            {"detail": "Tempo de resposta da API de maré excedido."},
            status=status.HTTP_504_GATEWAY_TIMEOUT,
        )

    except Exception:
        return Response(
            {"detail": "Erro interno ao consultar maré."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
from datetime import date
import requests as http_requests
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

@extend_schema(
    tags=['Maré'],
    summary="Consultar tábua de maré",
    description="Retorna informações da maré com base na latitude, longitude e estado",
    parameters=[
        OpenApiParameter(name='lat', description='Latitude', required=True, type=float),
        OpenApiParameter(name='lon', description='Longitude', required=True, type=float),
        OpenApiParameter(name='estado', description='Sigla do estado (ex: AL)', required=True, type=str),
    ],
    responses={
        200: OpenApiResponse(description="Dados da maré retornados com sucesso"),
        400: OpenApiResponse(description="Parâmetros inválidos"),
        500: OpenApiResponse(description="Erro ao consultar API externa")
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def get_tide_info(request):
    lat = request.query_params.get('lat')
    lon = request.query_params.get('lon')
    estado = request.query_params.get('estado')

    hoje = date.today()
    url = f"https://tabuamare.devtu.qzz.io/api/v1/geo-tabua-mare/[{lat},{lon}]/{estado}/{hoje.month}/[{hoje.day}]"

    try:
        response = http_requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0',
            'Accept': 'application/json'
        },
        timeout=7
    )
        return Response(response.json())
    except Exception:
        return Response({'error': 'Erro ao consultar maré'}, status=500)

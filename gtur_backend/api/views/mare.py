from datetime import date
import requests as http_requests
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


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
        })
        return Response(response.json())
    except Exception:
        return Response({'error': 'Erro ao consultar maré'}, status=500)

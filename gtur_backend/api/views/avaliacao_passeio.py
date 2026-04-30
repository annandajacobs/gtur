from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from api.models import AvaliacaoPasseio
from api.serializers import AvaliacaoPasseioSerializer

@extend_schema(
    tags=['Avaliações'],
    summary='Listar avaliações de passeios',
    description='Retorna todas as avaliações cadastradas para os passeios',
    responses=AvaliacaoPasseioSerializer(many=True)
)
@api_view(['GET'])
@permission_classes([AllowAny])
def get_avaliacoes_passeios(request):
    avaliacoes_passeios = AvaliacaoPasseio.objects.all()
    return Response(AvaliacaoPasseioSerializer(avaliacoes_passeios, many=True).data)
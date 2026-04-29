from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from api.models import AvaliacaoPasseio
from api.serializers import AvaliacaoPasseioSerializer

@api_view(['GET'])
@permission_classes([AllowAny])
def get_avaliacoes_passeios(request):
    avaliacoes_passeios = AvaliacaoPasseio.objects.all()
    return Response(AvaliacaoPasseioSerializer(avaliacoes_passeios, many=True).data)
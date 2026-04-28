from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from api.models import Lugar, Categoria
from api.serializers import LugarSerializer, LugarSimplificadoSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def listar_lugares(request):
    lugares = Lugar.objects.select_related('categoria').prefetch_related('fotos').all()
    return Response(LugarSerializer(lugares, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def listar_lugares_por_categoria(request, id):
    try:
        categoria = Categoria.objects.get(pk=id)
    except Categoria.DoesNotExist:
        return Response({'error': 'Categoria não encontrada'}, status=404)

    lugares = Lugar.objects.filter(categoria=categoria)
    return Response(LugarSerializer(lugares, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def buscar_lugar_por_id(request, id):
    try:
        lugar = Lugar.objects.select_related('categoria').prefetch_related('fotos', 'passeios').get(pk=id)
    except Lugar.DoesNotExist:
        return Response({'error': 'Lugar não encontrado'}, status=404)
    return Response(LugarSerializer(lugar).data)

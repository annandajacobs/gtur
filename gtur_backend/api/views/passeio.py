from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from api.models import Passeio
from api.serializers import PasseioSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def get_passeios(request):
    passeios = Passeio.objects.filter(status='ativo').select_related('categoria', 'lugar')
    return Response(PasseioSerializer(passeios, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_passeio_by_id(request, id):
    try:
        passeio = Passeio.objects.select_related('categoria', 'lugar').get(pk=id)
    except Passeio.DoesNotExist:
        return Response({'error': 'Passeio não encontrado'}, status=404)
    return Response(PasseioSerializer(passeio).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_passeios_por_categoria(request, categoria_id):
    passeios = Passeio.objects.filter(categoria_id=categoria_id, status='ativo').select_related('categoria')
    return Response(PasseioSerializer(passeios, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def criar_passeio(request):
    serializer = PasseioSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def atualizar_passeio(request, id):
    try:
        passeio = Passeio.objects.get(pk=id)
    except Passeio.DoesNotExist:
        return Response({'error': 'Passeio não encontrado'}, status=404)

    serializer = PasseioSerializer(passeio, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def deletar_passeio(request, id):
    try:
        passeio = Passeio.objects.get(pk=id)
    except Passeio.DoesNotExist:
        return Response({'error': 'Passeio não encontrado'}, status=404)

    passeio.status = 'inativo'
    passeio.save()
    return Response({'message': 'Passeio removido com sucesso'})

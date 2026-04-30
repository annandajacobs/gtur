from django.db import IntegrityError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiResponse

from api.models import Lugar, FavoritoLugar
from api.serializers import LugarSerializer

@extend_schema(
    tags=['Favoritos'],
    summary='Listar lugares favoritos',
    description='Retorna os lugares favoritos do usuário agrupados por categoria',
    responses={
        200: OpenApiResponse(description='Favoritos retornados com sucesso')
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_favoritos(request):
    categorias_padrao = {'Praias': [], 'Passeios Culturais': [], 'Lazer': []}
    resultado = {**categorias_padrao}

    favoritos = FavoritoLugar.objects.filter(usuario=request.user).select_related('lugar__categoria')
    for fav in favoritos:
        nome_cat = fav.lugar.categoria.nome
        if nome_cat not in resultado:
            resultado[nome_cat] = []
        resultado[nome_cat].append(
            LugarSerializer(fav.lugar, context={'request': request}).data
        )

    return Response({'categorias': resultado})

@extend_schema(
    tags=['Favoritos'],
    summary='Adicionar favorito',
    description='Adiciona um lugar aos favoritos do usuário',
    request=None,
    responses={
        200: OpenApiResponse(description='Favorito adicionado com sucesso'),
        400: OpenApiResponse(description='lugarId inválido ou já favoritado'),
        404: OpenApiResponse(description='Lugar não encontrado')
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_favorito(request):
    print("USER:", request.user)
    
    lugar_id = request.data.get('lugar_id')
    if not lugar_id:
        return Response({'error': 'lugarId é obrigatório'}, status=400)

    try:
        lugar = Lugar.objects.get(pk=lugar_id)
    except Lugar.DoesNotExist:
        return Response({'error': 'Lugar não encontrado'}, status=404)

    try:
        FavoritoLugar.objects.create(usuario=request.user, lugar=lugar)
        return Response({'message': 'Favorito adicionado com sucesso'})
    except IntegrityError:
        return Response({'error': 'Já favoritado'}, status=400)

@extend_schema(
    tags=['Favoritos'],
    summary='Remover favorito',
    description='Remove um lugar dos favoritos do usuário',
    request=None,
    responses={
        200: OpenApiResponse(description='Favorito removido com sucesso'),
        404: OpenApiResponse(description='Favorito não encontrado')
    }
)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_favorito(request):
    lugar_id = request.data.get('lugar_id')
    try:
        fav = FavoritoLugar.objects.get(usuario=request.user, lugar_id=lugar_id)
        fav.delete()
        return Response({'message': 'Favorito removido com sucesso'})
    except FavoritoLugar.DoesNotExist:
        return Response({'error': 'Favorito não encontrado'}, status=404)

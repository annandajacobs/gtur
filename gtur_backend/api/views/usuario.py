from django.db import IntegrityError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from api.models import Usuario
from api.serializers import UsuarioSerializer, UsuarioCriarSerializer, LoginSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def login_usuario(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        usuario = Usuario.objects.get(email=serializer.validated_data['email'])
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuário não encontrado'}, status=404)

    if not usuario.check_password(serializer.validated_data['senha']):
        return Response({'error': 'Senha incorreta'}, status=401)

    refresh = RefreshToken.for_user(usuario)
    return Response({
        'message': 'Login realizado com sucesso',
        'token': str(refresh.access_token),
        'refresh': str(refresh),
        'usuario': UsuarioSerializer(usuario).data
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def criar_usuario(request):
    serializer = UsuarioCriarSerializer(data=request.data)
    if serializer.is_valid():
        try:
            usuario = serializer.save()
            return Response({
                'message': 'Usuário criado com sucesso.',
                'usuario': UsuarioSerializer(usuario).data
            }, status=201)
        except IntegrityError:
            return Response({'error': 'Este e-mail já está cadastrado.'}, status=400)
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listar_usuarios(request):
    usuarios = Usuario.objects.all()
    return Response(UsuarioSerializer(usuarios, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def buscar_usuario_por_id(request, id):
    try:
        usuario = Usuario.objects.get(pk=id)
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuário não encontrado'}, status=404)
    return Response(UsuarioSerializer(usuario).data)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def atualizar_usuario(request, id):
    try:
        usuario = Usuario.objects.get(pk=id)
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuário não encontrado'}, status=404)

    dados = request.data.copy()
    if 'senha' in dados:
        usuario.set_password(dados.pop('senha'))
        usuario.save()

    serializer = UsuarioSerializer(usuario, data=dados, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def deletar_usuario(request, id):
    try:
        usuario = Usuario.objects.get(pk=id)
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuário não encontrado'}, status=404)
    usuario.delete()
    return Response({'message': 'Usuário removido com sucesso'})

from django.db import IntegrityError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse

from api.models import Usuario
from api.serializers import UsuarioSerializer, UsuarioCriarSerializer, LoginSerializer

@extend_schema(
    tags=['Usuários'],
    summary='Login de usuário',
    description='Realiza autenticação e retorna tokens JWT',
    request=LoginSerializer,
    responses={
        200: OpenApiResponse(description='Login realizado com sucesso'),
        401: OpenApiResponse(description='Senha incorreta'),
        404: OpenApiResponse(description='Usuário não encontrado')
    }
)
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

@extend_schema(
    tags=['Usuários'],
    summary='Criar usuário',
    description='Cria um novo usuário no sistema',
    request=UsuarioCriarSerializer,
    responses={
        201: UsuarioSerializer,
        400: OpenApiResponse(description='Dados inválidos ou e-mail já cadastrado')
    }
)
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

@extend_schema(
    tags=['Usuários'],
    summary='Listar usuários',
    description='Retorna todos os usuários cadastrados',
    responses=UsuarioSerializer(many=True)
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def listar_usuarios(request):
    usuarios = Usuario.objects.all()
    return Response(UsuarioSerializer(usuarios, many=True).data)

@extend_schema(
    tags=['Usuários'],
    summary='Buscar usuário por ID',
    description='Retorna um usuário específico',
    responses={
        200: UsuarioSerializer,
        404: OpenApiResponse(description='Usuário não encontrado')
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def buscar_usuario_por_id(request, id):
    try:
        usuario = Usuario.objects.get(pk=id)
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuário não encontrado'}, status=404)
    return Response(UsuarioSerializer(usuario).data)

@extend_schema(
    tags=['Usuários'],
    summary='Atualizar usuário',
    description='Atualiza dados de um usuário (PUT ou PATCH)',
    request=UsuarioSerializer,
    responses={
        200: UsuarioSerializer,
        400: OpenApiResponse(description='Dados inválidos'),
        404: OpenApiResponse(description='Usuário não encontrado')
    }
)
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

@extend_schema(
    tags=['Usuários'],
    summary='Remover usuário',
    description='Remove um usuário do sistema',
    responses={
        200: OpenApiResponse(description='Usuário removido com sucesso'),
        404: OpenApiResponse(description='Usuário não encontrado')
    }
)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def deletar_usuario(request, id):
    try:
        usuario = Usuario.objects.get(pk=id)
    except Usuario.DoesNotExist:
        return Response({'error': 'Usuário não encontrado'}, status=404)
    usuario.delete()
    return Response({'message': 'Usuário removido com sucesso'})

from django.db import IntegrityError

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from interacoes.models import AvaliacaoLugar
from interacoes.serializers.avaliacao_lugar_serializer import (
    AvaliacaoLugarPublicaSerializer,
    AvaliacaoLugarSerializer,
)


@extend_schema(
    tags=["avaliacoes"],
    summary="Listar avaliações de um lugar",
    description="Retorna todas as avaliações de um lugar específico, sem dados de quem avaliou.",
    parameters=[
        OpenApiParameter(
            name="lugar_id",
            description="ID do lugar",
            required=True,
            type=int,
            location=OpenApiParameter.PATH,
        )
    ],
    responses={
        200: AvaliacaoLugarPublicaSerializer(many=True),
        404: OpenApiResponse(description="Nenhuma avaliação encontrada"),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_avaliacoes_lugar_view(request, lugar_id):
    avaliacoes = (
        AvaliacaoLugar.objects
        .filter(lugar_id=lugar_id)
    )

    if not avaliacoes.exists():
        return Response(
            {"detail": "Nenhuma avaliação encontrada para este lugar."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = AvaliacaoLugarPublicaSerializer(avaliacoes, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["avaliacoes"],
    summary="Criar avaliação de lugar",
    description="Cria uma avaliação de lugar para o usuário autenticado.",
    request=AvaliacaoLugarSerializer,
    responses={
        201: AvaliacaoLugarSerializer,
        400: OpenApiResponse(description="Dados inválidos"),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def criar_avaliacao_lugar_view(request):
    serializer = AvaliacaoLugarSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        avaliacao = serializer.save(usuario=request.user)
    except IntegrityError:
        return Response(
            {"detail": "Você já avaliou este lugar."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        AvaliacaoLugarSerializer(avaliacao).data,
        status=status.HTTP_201_CREATED,
    )


@extend_schema(
    tags=["avaliacoes"],
    summary="Listar avaliações de lugares feitas por um usuário",
    description="Retorna todas as avaliações de lugares feitas pelo usuário autenticado.",
    responses={
        200: AvaliacaoLugarSerializer(many=True),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def listar_avaliacoes_lugar_usuario_view(request):
    avaliacoes = (
        AvaliacaoLugar.objects
        .filter(usuario=request.user)
        .select_related("usuario", "lugar")
    )

    serializer = AvaliacaoLugarSerializer(avaliacoes, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)
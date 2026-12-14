from django.db import IntegrityError

from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from interacoes.models import AvaliacaoPasseio
from interacoes.serializers.avaliacao_passeio_serializer import (
    AvaliacaoDestaqueSerializer,
    AvaliacaoPasseioPublicaSerializer,
    AvaliacaoPasseioSerializer,
)


@extend_schema(
    tags=["avaliacoes"],
    summary="Listar avaliações de um passeio",
    description="Retorna todas as avaliações de um passeio específico, sem dados de quem avaliou.",
    parameters=[
        OpenApiParameter(
            name="passeio_id",
            description="ID do passeio",
            required=True,
            type=int,
            location=OpenApiParameter.PATH,
        )
    ],
    responses={
        200: AvaliacaoPasseioPublicaSerializer(many=True),
    },
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_avaliacoes_passeio_view(request, passeio_id):
    avaliacoes = (
        AvaliacaoPasseio.objects
        .filter(passeio_id=passeio_id)
    )

    serializer = AvaliacaoPasseioPublicaSerializer(avaliacoes, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    tags=["avaliacoes"],
    summary="Criar avaliação de passeio",
    description="Cria uma avaliação de passeio para o usuário autenticado.",
    request=AvaliacaoPasseioSerializer,
    responses={
        201: AvaliacaoPasseioSerializer,
        400: OpenApiResponse(description="Dados inválidos"),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def criar_avaliacao_passeio_view(request):
    serializer = AvaliacaoPasseioSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        avaliacao = serializer.save(usuario=request.user)
    except IntegrityError:
        return Response(
            {"detail": "Você já avaliou este passeio."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        AvaliacaoPasseioSerializer(avaliacao).data,
        status=status.HTTP_201_CREATED,
    )


@extend_schema(
    tags=["avaliacoes"],
    summary="Listar avaliações de passeios feitas por um usuário",
    description="Retorna todas as avaliações de passeios feitas pelo usuário autenticado.",
    responses={
        200: AvaliacaoPasseioSerializer(many=True),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def listar_avaliacoes_passeio_usuario_view(request):
    avaliacoes = (
        AvaliacaoPasseio.objects
        .filter(usuario=request.user)
        .select_related("usuario", "passeio")
    )

    serializer = AvaliacaoPasseioSerializer(avaliacoes, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)

MAX_DESTAQUES = 6
NOTA_MINIMA_DESTAQUE = 4


@extend_schema(
    tags=["avaliacoes"],
    summary="Avaliações em destaque",
    description=(
        f"Até {MAX_DESTAQUES} avaliações com nota {NOTA_MINIMA_DESTAQUE} ou 5 e comentário, de passeios ativos. "
        "As de 5 estrelas vêm primeiro e, dentro de cada nota, as mais recentes. "
        "Nenhum dado de quem avaliou é enviado."
    ),
    responses={200: AvaliacaoDestaqueSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def avaliacoes_destaque_view(request):
    avaliacoes = (
        AvaliacaoPasseio.objects
        .filter(nota__gte=NOTA_MINIMA_DESTAQUE, passeio__ativo=True, comentario__isnull=False)
        .exclude(comentario__regex=r"^\s*$")
        .select_related("passeio")
        .order_by("-nota", "-criado_em")[:MAX_DESTAQUES]
    )
    return Response(AvaliacaoDestaqueSerializer(avaliacoes, many=True).data, status=status.HTTP_200_OK)

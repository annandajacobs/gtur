from django.conf import settings
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle

from turismo.models import ConversaAssistente, FotoPasseio
from turismo.services.assistente import TAMANHO_MAXIMO_MENSAGEM, ConversaEsgotada, responder
from turismo.services.llm import ErroLLM


class AssistenteThrottle(SimpleRateThrottle):
    """Limita mensagens por IP para um visitante não esgotar a cota do modelo."""

    scope = "assistente"

    def get_rate(self):
        return settings.ASSISTENTE_LIMITE_POR_IP

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class MensagemSerializer(serializers.Serializer):
    mensagem = serializers.CharField(max_length=TAMANHO_MAXIMO_MENSAGEM)
    conversa_id = serializers.UUIDField(required=False, allow_null=True)


class CartaoPasseioSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nome = serializers.CharField()
    preco = serializers.FloatField()
    preco_sem_desconto = serializers.FloatField(allow_null=True)
    foto = serializers.URLField(allow_null=True)


def _com_fotos(cartoes, request):
    """Põe nos cards a URL da foto mais recente de cada passeio (uma consulta só).
    A foto não entra nas ferramentas: o modelo não precisa dela."""
    fotos = {}
    for foto in FotoPasseio.objects.filter(passeio_id__in=[c["id"] for c in cartoes]).order_by("-criado_em"):
        fotos.setdefault(foto.passeio_id, request.build_absolute_uri(foto.imagem.url))
    return [{**c, "foto": fotos.get(c["id"])} for c in cartoes]


@extend_schema(
    tags=["assistente"],
    summary="Conversar com o assistente de passeios",
    description=(
        "Envia uma mensagem ao assistente. Sem conversa_id, começa uma conversa nova; "
        "com ele, continua a conversa. Os passeios e preços da resposta vêm do banco. "
        "Se o modelo estiver no limite de uso, responde com uma busca simples (modo 'busca_simples')."
    ),
    request=MensagemSerializer,
    responses={
        200: inline_serializer(
            name="RespostaAssistente",
            fields={
                "conversa_id": serializers.UUIDField(allow_null=True),
                "resposta": serializers.CharField(),
                "passeios": CartaoPasseioSerializer(many=True),
                "pedido": serializers.DictField(allow_null=True),
                "modo": serializers.ChoiceField(choices=["assistente", "busca_simples"]),
            },
        ),
        400: OpenApiResponse(description="Mensagem inválida ou conversa no limite de mensagens"),
        404: OpenApiResponse(description="Conversa não encontrada"),
        429: OpenApiResponse(description="Muitas mensagens deste IP"),
        503: OpenApiResponse(description="Assistente indisponível"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([AssistenteThrottle])
def assistente_view(request):
    entrada = MensagemSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    conversa_id = entrada.validated_data.get("conversa_id")

    if conversa_id:
        try:
            conversa = ConversaAssistente.objects.get(pk=conversa_id)
        except ConversaAssistente.DoesNotExist:
            return Response(
                {"detail": "Conversa não encontrada. Comece uma nova."},
                status=status.HTTP_404_NOT_FOUND,
            )
    else:
        conversa = ConversaAssistente()

    try:
        resposta = responder(conversa, entrada.validated_data["mensagem"])
    except ConversaEsgotada:
        return Response(
            {"detail": "Esta conversa chegou ao limite de mensagens. Comece uma nova."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except ErroLLM:
        return Response(
            {"detail": "O assistente está indisponível no momento. Tente de novo em instantes."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response(
        {
            # Na busca simples nada é salvo: a conversa continua de onde estava.
            "conversa_id": conversa.pk if conversa.mensagens_do_usuario else None,
            "resposta": resposta.texto,
            "passeios": _com_fotos(resposta.passeios, request),
            "pedido": resposta.pedido,
            "modo": resposta.modo,
        },
        status=status.HTTP_200_OK,
    )

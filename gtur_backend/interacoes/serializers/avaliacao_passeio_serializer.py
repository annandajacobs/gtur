from rest_framework import serializers

from interacoes.models import AvaliacaoPasseio


class AvaliacaoPasseioSerializer(serializers.ModelSerializer):
    usuario = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = AvaliacaoPasseio
        fields = [
            "id",
            "usuario",
            "passeio",
            "nota",
            "comentario",
            "criado_em",
            "atualizado_em",
        ]
        read_only_fields = [
            "id",
            "usuario",
            "criado_em",
            "atualizado_em",
        ]


class AvaliacaoPasseioPublicaSerializer(serializers.ModelSerializer):
    """Avaliação para quem não está logado: sem nenhum dado de quem avaliou."""

    class Meta:
        model = AvaliacaoPasseio
        fields = ["id", "passeio", "nota", "comentario", "criado_em", "atualizado_em"]


class AvaliacaoDestaqueSerializer(serializers.ModelSerializer):
    """Avaliação para a vitrine da página inicial: sem nenhum dado de quem avaliou."""

    passeio = serializers.SerializerMethodField()

    class Meta:
        model = AvaliacaoPasseio
        fields = ["id", "nota", "comentario", "passeio", "criado_em"]

    def get_passeio(self, obj):
        return {"id": obj.passeio_id, "nome": obj.passeio.nome}

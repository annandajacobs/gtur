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
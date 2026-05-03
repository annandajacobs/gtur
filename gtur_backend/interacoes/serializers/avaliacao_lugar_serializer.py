from rest_framework import serializers

from interacoes.models import AvaliacaoLugar


class AvaliacaoLugarSerializer(serializers.ModelSerializer):
    usuario = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = AvaliacaoLugar
        fields = [
            "id",
            "usuario",
            "lugar",
            "nota",
            "comentario",
            "seguranca",
            "acessibilidade",
            "limpeza",
            "custo_beneficio",
            "criado_em",
            "atualizado_em",
        ]
        read_only_fields = [
            "id",
            "usuario",
            "criado_em",
            "atualizado_em",
        ]
from rest_framework import serializers

from turismo.models import Combo
from turismo.serializers.passeio_serializer import PasseioSerializer


class ComboSerializer(serializers.ModelSerializer):
    passeios = PasseioSerializer(many=True, read_only=True)

    preco_original = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    preco_atual = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    tem_promocao_ativa = serializers.BooleanField(read_only=True)

    class Meta:
        model = Combo
        fields = [
            "id",
            "nome",
            "descricao",
            "ativo",
            "passeios",
            "preco_original",
            "preco_atual",
            "tem_promocao_ativa",
            "criado_em",
            "atualizado_em",
        ]

        read_only_fields = [
            "id",
            "passeios",
            "preco_original",
            "preco_atual",
            "tem_promocao_ativa",
            "criado_em",
            "atualizado_em",
        ]
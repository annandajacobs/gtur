from rest_framework import serializers

from turismo.models import Passeio, Categoria, Lugar
from turismo.serializers.categoria_serializer import CategoriaSerializer
from turismo.serializers.lugar_serializer import LugarSerializer
from turismo.serializers.foto_passeio_serializer import FotoPasseioSerializer


class PasseioSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    lugar = LugarSerializer(read_only=True)
    fotos = FotoPasseioSerializer(many=True, read_only=True)
    total_favoritos = serializers.IntegerField(read_only=True)

    preco_atual = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    tem_promocao_ativa = serializers.BooleanField(read_only=True)

    categoria_id = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(),
        source="categoria",
        write_only=True,
    )

    lugar_id = serializers.PrimaryKeyRelatedField(
        queryset=Lugar.objects.all(),
        source="lugar",
        write_only=True,
    )

    class Meta:
        model = Passeio
        fields = [
            "id",
            "nome",
            "descricao",
            "preco",
            "preco_atual",
            "tem_promocao_ativa",
            "ativo",
            "categoria",
            "categoria_id",
            "lugar",
            "lugar_id",
            "criado_em",
            "atualizado_em",
            "fotos",
            "total_favoritos",
        ]

        read_only_fields = [
            "id",
            "categoria",
            "lugar",
            "fotos",
            "total_favoritos",
            "preco_atual",
            "tem_promocao_ativa",
            "criado_em",
            "atualizado_em",
        ]
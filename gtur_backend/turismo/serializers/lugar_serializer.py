from rest_framework import serializers

from turismo.models import Lugar
from turismo.serializers.categoria_serializer import CategoriaSerializer
from turismo.serializers.foto_lugar_serializer import FotoLugarSerializer


class LugarSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    fotos = FotoLugarSerializer(many=True, read_only=True)
    total_favoritos = serializers.IntegerField(read_only=True)

    class Meta:
        model = Lugar
        fields = [
            "id",
            "nome",
            "descricao",
            "endereco",
            "latitude",
            "longitude",
            "categoria",
            "fotos",
            "total_favoritos",
            "criado_em",
        ]
from rest_framework import serializers

from turismo.models import Lugar
from turismo.serializers.categoria_serializer import CategoriaSerializer


class LugarSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)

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
        ]
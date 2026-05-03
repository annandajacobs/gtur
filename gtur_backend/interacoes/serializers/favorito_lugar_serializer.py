from rest_framework import serializers

from interacoes.models import FavoritoLugar
from turismo.serializers import LugarSerializer


class FavoritoLugarSerializer(serializers.ModelSerializer):
    lugar = LugarSerializer(read_only=True)

    class Meta:
        model = FavoritoLugar
        fields = [
            "id",
            "lugar",
            "criado_em",
        ]
        
from rest_framework import serializers

from interacoes.models import FavoritoPasseio
from turismo.serializers import PasseioSerializer


class FavoritoPasseioSerializer(serializers.ModelSerializer):
    passeio = PasseioSerializer(read_only=True)

    class Meta:
        model = FavoritoPasseio
        fields = [
            "id",
            "passeio",
            "criado_em",
        ]
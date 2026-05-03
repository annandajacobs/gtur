from rest_framework import serializers

from turismo.models import FotoLugar


class FotoLugarSerializer(serializers.ModelSerializer):
    class Meta:
        model = FotoLugar
        fields = [
            "id",
            "imagem",
            "criado_em",
        ]
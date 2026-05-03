from rest_framework import serializers

from turismo.models import FotoPasseio


class FotoPasseioSerializer(serializers.ModelSerializer):
    imagem = serializers.ImageField(read_only=True)

    class Meta:
        model = FotoPasseio
        fields = [
            "id",
            "imagem",
            "criado_em",
        ]
        read_only_fields = [
            "id",
            "imagem",
            "criado_em",
        ]
from rest_framework import serializers
from api.models import AvaliacaoPasseio

class AvaliacaoPasseioSerializer(serializers.ModelSerializer):
    class Meta:
        model = AvaliacaoPasseio
        fields = ['id', 'nome', 'texto', 'estrelas', 'criado_em']
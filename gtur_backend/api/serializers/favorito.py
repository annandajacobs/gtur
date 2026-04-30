from rest_framework import serializers
from api.models import FavoritoLugar, FavoritoPasseio, Lugar, Passeio
from .lugar import LugarSerializer
from .passeio import PasseioSerializer

class FavoritoLugarSerializer(serializers.ModelSerializer):
    lugar = LugarSerializer(read_only=True)
    lugar_id = serializers.PrimaryKeyRelatedField(
        queryset=Lugar.objects.all(),
        source='lugar',
        write_only=True
    )

    class Meta:
        model = FavoritoLugar
        fields = ['id', 'lugar', 'lugar_id']


class FavoritoPasseioSerializer(serializers.ModelSerializer):
    passeio = PasseioSerializer(read_only=True)
    passeio_id = serializers.PrimaryKeyRelatedField(
        queryset=Passeio.objects.all(),
        source='passeio',
        write_only=True
    )

    class Meta:
        model = FavoritoPasseio
        fields = ['id', 'passeio', 'passeio_id']
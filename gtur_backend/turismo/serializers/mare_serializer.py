from rest_framework import serializers

from turismo.models import Mare


class MareSerializer(serializers.ModelSerializer):
    hora = serializers.TimeField(format="%H:%M")
    altura = serializers.FloatField()

    class Meta:
        model = Mare
        fields = ["hora", "altura", "tipo"]


class MaresDoDiaSerializer(serializers.Serializer):
    porto = serializers.CharField()
    data = serializers.DateField()
    mares = MareSerializer(many=True)

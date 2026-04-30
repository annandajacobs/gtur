from rest_framework import serializers
from api.models import Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'nome', 'email']


class UsuarioCriarSerializer(serializers.ModelSerializer):
    senha = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = Usuario
        fields = ['id', 'nome', 'email', 'senha']

    def create(self, validated_data):
        return Usuario.objects.create_user(
            email=validated_data['email'],
            nome=validated_data['nome'],
            password=validated_data['senha']
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    senha = serializers.CharField()

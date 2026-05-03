from django.contrib.auth import authenticate
from rest_framework import serializers

from core.serializers.usuario_serializer import UsuarioSerializer


class LoginUsuarioSerializer(serializers.Serializer):
    email = serializers.EmailField()
    senha = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        senha = attrs["senha"]

        usuario = authenticate(
            request=self.context.get("request"),
            username=email,
            password=senha,
        )

        if not usuario:
            raise serializers.ValidationError({
                "detail": "E-mail ou senha inválidos."
            })

        if not usuario.is_active:
            raise serializers.ValidationError({
                "detail": "Usuário inativo."
            })

        attrs["usuario"] = usuario
        return attrs
    
class LoginUsuarioResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    access = serializers.CharField()
    refresh = serializers.CharField()
    usuario = UsuarioSerializer()
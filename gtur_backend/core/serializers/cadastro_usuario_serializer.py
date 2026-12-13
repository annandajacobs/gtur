from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

from core.models import Usuario


class CadastroUsuarioSerializer(serializers.ModelSerializer):
    senha = serializers.CharField(write_only=True, min_length=8)
    confirmar_senha = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = Usuario
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "telefone",
            "senha",
            "confirmar_senha",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        email = value.lower().strip()

        if Usuario.objects.filter(email=email).exists():
            raise serializers.ValidationError("Já existe um usuário com este e-mail.")

        return email

    def validate(self, attrs):
        if attrs["senha"] != attrs["confirmar_senha"]:
            raise serializers.ValidationError({
                "confirmar_senha": "As senhas não conferem."
            })

        dados = {k: v for k, v in attrs.items() if k not in ("senha", "confirmar_senha")}
        try:
            validate_password(attrs["senha"], user=Usuario(**dados))
        except ValidationError as e:
            raise serializers.ValidationError({"senha": e.messages})

        return attrs

    def create(self, validated_data):
        senha = validated_data.pop("senha")
        validated_data.pop("confirmar_senha")

        usuario = Usuario(**validated_data)
        usuario.set_password(senha)
        usuario.save()

        return usuario


class CadastroUsuarioResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    access = serializers.CharField()
    refresh = serializers.CharField()
    usuario = CadastroUsuarioSerializer()
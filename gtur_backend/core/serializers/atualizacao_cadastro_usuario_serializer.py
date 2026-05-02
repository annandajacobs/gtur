from rest_framework import serializers

from core.models import Usuario


class AtualizacaoCadastroUsuarioSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)

    class Meta:
        model = Usuario
        fields = [
            "email",
            "first_name",
            "last_name",
            "telefone",
        ]

    def validate_email(self, value):
        email = value.lower().strip()

        if Usuario.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Já existe um usuário com este e-mail.")

        return email

    def update(self, instance, validated_data):
        instance.email = validated_data.get("email", instance.email)
        instance.first_name = validated_data.get("first_name", instance.first_name)
        instance.last_name = validated_data.get("last_name", instance.last_name)
        instance.telefone = validated_data.get("telefone", instance.telefone)
        instance.save()

        return instance


class UsuarioAtualizacaoResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    telefone = serializers.CharField()


class AtualizacaoCadastroUsuarioResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    usuario = UsuarioAtualizacaoResponseSerializer()
from rest_framework import serializers

from core.models import Usuario


class AtualizacaoCadastroUsuarioSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)

    class Meta:
        model = Usuario
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "telefone",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        email = value.lower().strip()

        qs = Usuario.objects.filter(email=email)

        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise serializers.ValidationError("Já existe um usuário com este e-mail.")

        return email
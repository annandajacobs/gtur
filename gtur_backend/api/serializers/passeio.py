from rest_framework import serializers
from api.models import Passeio, Categoria, Lugar
from .categoria import CategoriaSerializer
from .lugar import LugarSimplificadoSerializer, FotoSerializer


class PasseioSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    categoriaId = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), source='categoria', write_only=True, required=False
    )
    lugar = LugarSimplificadoSerializer(read_only=True)
    lugarId = serializers.PrimaryKeyRelatedField(
        queryset=Lugar.objects.all(), source='lugar', write_only=True, required=False, allow_null=True
    )
    fotos = FotoSerializer(many=True, read_only=True)

    class Meta:
        model = Passeio
        fields = ['id', 'nome', 'descricao', 'preco', 'status', 'categoria', 'categoriaId', 'lugar', 'lugarId', 'criado_em', 'fotos']

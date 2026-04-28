from rest_framework import serializers
from api.models import Lugar, Foto
from .categoria import CategoriaSerializer


class FotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Foto
        fields = ['id', 'caminho']


class LugarSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    categoriaId = serializers.PrimaryKeyRelatedField(
        queryset=__import__('api.models', fromlist=['Categoria']).Categoria.objects.all(),
        source='categoria',
        write_only=True
    )
    fotos = FotoSerializer(many=True, read_only=True)

    class Meta:
        model = Lugar
        fields = ['id', 'nome', 'descricao', 'endereco', 'latitude', 'longitude', 'categoria', 'categoriaId', 'fotos']


class LugarSimplificadoSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)

    class Meta:
        model = Lugar
        fields = ['id', 'nome', 'descricao', 'endereco', 'latitude', 'longitude', 'categoria']

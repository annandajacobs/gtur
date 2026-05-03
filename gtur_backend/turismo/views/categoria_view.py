from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from turismo.models import Categoria
from turismo.serializers.categoria_serializer import CategoriaSerializer


@extend_schema(
    tags=["categorias"],
    summary="Listar categorias",
    description="Retorna todas as categorias disponíveis.",
    responses={200: CategoriaSerializer(many=True)},
)
@api_view(["GET"])
@permission_classes([AllowAny])
def listar_categorias_view(request):
    categorias = Categoria.objects.all()

    serializer = CategoriaSerializer(categorias, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiResponse

from api.models import Categoria
from api.serializers import CategoriaSerializer

@extend_schema(
    tags=['Categorias'],
    summary='Listar categorias',
    description='Retorna todas as categorias cadastradas no sistema',
    responses={
        200: CategoriaSerializer(many=True),
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def get_categorias(request):
    categorias = Categoria.objects.all()
    return Response(CategoriaSerializer(categorias, many=True).data)

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from api.models import Categoria
from api.serializers import CategoriaSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def get_categorias(request):
    categorias = Categoria.objects.all()
    return Response(CategoriaSerializer(categorias, many=True).data)

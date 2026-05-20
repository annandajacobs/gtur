from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from turismo.services.sugestao_service import recomendar


@api_view(['POST'])
@permission_classes([AllowAny])
def sugestao_view(request):
    busca = request.data.get('busca', '').strip()

    if not busca:
        return Response(
            {"erro": "O campo 'busca' é obrigatório."},
            status=status.HTTP_400_BAD_REQUEST
        )

    sugestoes = recomendar(busca)

    if not sugestoes:
        return Response(
            {"mensagem": "Nenhum passeio encontrado para essa descrição.", "sugestoes": []},
            status=status.HTTP_200_OK
        )

    return Response({"sugestoes": sugestoes}, status=status.HTTP_200_OK)
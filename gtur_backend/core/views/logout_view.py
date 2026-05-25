from django.conf import settings
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


@extend_schema(
    summary="Logout do usuário",
    description="Invalida os tokens contidos nos cookies HttpOnly e remove os cookies locais.",
    responses={
        200: OpenApiResponse(description="Logout realizado com sucesso"),
        400: OpenApiResponse(description="Token inválido"),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    jwt_settings = getattr(settings, "SIMPLE_JWT", {})
    refresh_cookie_name = jwt_settings.get("AUTH_COOKIE_REFRESH", "refresh_token")
    
    # Extrai o token de atualização diretamente dos cookies passados nativamente pelo navegador
    refresh_token = request.COOKIES.get(refresh_cookie_name)

    if refresh_token:
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            pass 

    response = Response({"message": "Logout realizado com sucesso."}, status=status.HTTP_200_OK)
    
    # Remove as estruturas de cookies limpando o armazenamento do cliente
    response.delete_cookie(jwt_settings.get("AUTH_COOKIE", "access_token"))
    response.delete_cookie(refresh_cookie_name)
    
    return response
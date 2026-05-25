from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed

class JWTCookieAuthentication(JWTAuthentication):
    """
    Classe customizada de autenticação para extrair e validar o token do Simple JWT 
    diretamente de um cookie HTTP protegido com a flag HttpOnly.
    """
    def authenticate(self, request):
        jwt_settings = getattr(settings, "SIMPLE_JWT", {})
        cookie_name = jwt_settings.get("AUTH_COOKIE", "access_token")
        
        # Extrai a string pura do token contida nos cookies interceptados pelo servidor
        raw_token = request.COOKIES.get(cookie_name)
        
        # Se não houver cookie com esse nome, permite que o DRF tente outras autenticações ou barre na permissão
        if raw_token is None:
            return None

        try:
            # Valida e descriptografa o token usando a chave secreta definida no settings.py
            validated_token = self.get_validated_token(raw_token)
            
            # Localiza o modelo de usuário associado ao ID contido no payload do JWT
            user = self.get_user(validated_token)
            
            # Retorna a tupla exigida pelo Django REST Framework para validar o escopo IsAuthenticated
            return user, validated_token
            
        except (InvalidToken, AuthenticationFailed):
            # Se o token do cookie estiver expirado ou corrompido, invalida a requisição de imediato
            return None
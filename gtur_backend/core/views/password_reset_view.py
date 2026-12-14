from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.csrf import csrf_exempt
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator

from core.utils.limites import LimiteRecuperacaoSenha

User = get_user_model()


def _erro_de_senha(senha, usuario):
    """Aplica AUTH_PASSWORD_VALIDATORS e devolve a mensagem de erro, ou None."""
    if not isinstance(senha, str) or not senha:
        return "Nova senha não fornecida."
    try:
        validate_password(senha, user=usuario)
    except ValidationError as e:
        return " ".join(e.messages)
    return None


@extend_schema(
    summary="Solicitação de redefinição de senha",
    description="Envia as instruções de redefinição de senha para o e-mail informado.",
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "format": "email", "example": "usuario@email.com"}
            },
            "required": ["email"],
        }
    },
    responses={
        200: OpenApiResponse(description="Instruções enviadas com sucesso"),
        400: OpenApiResponse(description="E-mail ausente ou inválido"),
        429: OpenApiResponse(description="Muitas solicitações deste IP"),
    },
)
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LimiteRecuperacaoSenha])
def password_reset_request_view(request):
    email = request.data.get('email')
    if not email:
        return Response({"error": "O e-mail é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)
    
    form = PasswordResetForm({'email': email})
    if form.is_valid():
        frontend = urlsplit(settings.FRONTEND_URL)
        form.save(
            request=request,
            use_https=frontend.scheme == 'https',
            domain_override=frontend.netloc + frontend.path.rstrip('/'),
            email_template_name='registration/password_reset_email.html',
            subject_template_name='registration/password_reset_subject.txt'
        )
        return Response({"message": "Instruções enviadas para o console."}, status=status.HTTP_200_OK)
    
    return Response({"error": "E-mail inválido."}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Confirmação de redefinição de senha",
    description="Valida o token e redefine a senha do usuário.",
    parameters=[
        OpenApiParameter(name="uidb64", location="path", description="ID do usuário codificado em base64", required=True, type=str),
        OpenApiParameter(name="token", location="path", description="Token de redefinição de senha", required=True, type=str),
    ],
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "new_password1": {"type": "string", "format": "password", "example": "NovaSenha@123"}
            },
            "required": ["new_password1"],
        }
    },
    responses={
        200: OpenApiResponse(description="Senha alterada com sucesso"),
        400: OpenApiResponse(description="Nova senha não fornecida ou link inválido/expirado"),
        429: OpenApiResponse(description="Muitas tentativas deste IP"),
    },
)
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LimiteRecuperacaoSenha])
def password_reset_confirm_view(request, uidb64, token):
    nova_senha = request.data.get('new_password1')
    
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        erro = _erro_de_senha(nova_senha, user)
        if erro:
            return Response({"error": erro}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(nova_senha)
        user.save()
        return Response({"message": "Senha alterada com sucesso!"}, status=status.HTTP_200_OK)
    
    return Response({"error": "Link inválido ou expirado."}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Alteração de senha do usuário autenticado",
    description="Altera a senha do usuário logado informando a senha atual e a nova senha.",
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "senha_atual": {"type": "string", "format": "password"},
                "nova_senha": {"type": "string", "format": "password"},
            },
            "required": ["senha_atual", "nova_senha"],
        }
    },
    responses={
        200: OpenApiResponse(description="Senha alterada com sucesso"),
        400: OpenApiResponse(description="Senha atual incorreta ou nova senha inválida"),
        401: OpenApiResponse(description="Não autenticado"),
    },
)
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def alterar_senha_view(request):
    senha_atual = request.data.get("senha_atual")
    nova_senha = request.data.get("nova_senha")

    if not request.user.check_password(senha_atual):
        return Response(
            {"erro": "Senha atual incorreta."},
            status=status.HTTP_400_BAD_REQUEST
        )

    erro = _erro_de_senha(nova_senha, request.user)
    if erro:
        return Response({"erro": erro}, status=status.HTTP_400_BAD_REQUEST)

    request.user.set_password(nova_senha)
    request.user.save()

    return Response(
        {"message": "Senha alterada com sucesso."},
        status=status.HTTP_200_OK
    )
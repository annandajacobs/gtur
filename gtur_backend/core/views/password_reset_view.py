from django.contrib.auth.forms import PasswordResetForm
from django.views.decorators.csrf import csrf_exempt
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator

User = get_user_model()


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
    },
)
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request_view(request):
    email = request.data.get('email')
    if not email:
        return Response({"error": "O e-mail é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)
    
    form = PasswordResetForm({'email': email})
    if form.is_valid():
        form.save(
            request=request,
            use_https=False,
            domain_override='localhost:5173', 
            email_template_name='registration/password_reset_email.html',
            subject_template_name='registration/password_reset_subject.txt',
            extra_email_context={'protocol': 'http'}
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
    },
)
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm_view(request, uidb64, token):
    nova_senha = request.data.get('new_password1')
    
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if nova_senha:
            user.set_password(nova_senha)
            user.save()
            return Response({"message": "Senha alterada com sucesso!"}, status=status.HTTP_200_OK)
        return Response({"error": "Nova senha não fornecida."}, status=status.HTTP_400_BAD_REQUEST)
    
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
        400: OpenApiResponse(description="Senha atual incorreta"),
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

    request.user.set_password(nova_senha)
    request.user.save()

    return Response(
        {"message": "Senha alterada com sucesso."},
        status=status.HTTP_200_OK
    )
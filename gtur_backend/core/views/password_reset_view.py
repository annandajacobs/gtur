from django.contrib.auth.forms import PasswordResetForm
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator

User = get_user_model()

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

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm_view(request, uidb64, token):
    nova_senha = request.data.get('new_password1')
    
    try:
        # Decodifica o ID do usuário vindo da URL
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    # Valida se o token ainda é válido para este usuário específico
    if user is not None and default_token_generator.check_token(user, token):
        if nova_senha:
            user.set_password(nova_senha)
            user.save()
            return Response({"message": "Senha alterada com sucesso!"}, status=status.HTTP_200_OK)
        return Response({"error": "Nova senha não fornecida."}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({"error": "Link inválido ou expirado."}, status=status.HTTP_400_BAD_REQUEST)
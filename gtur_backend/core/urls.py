from django.urls import path
from django.views.decorators.csrf import csrf_exempt

from core.views.password_reset_view import password_reset_request_view, password_reset_confirm_view, alterar_senha_view
from core.views.token_refresh_view import TokenRefreshCookieView
from core.views import (
    cadastro_usuario_view, 
    atualizacao_cadastro_usuario_view, 
    login_view, 
    dados_usuario_view, 
    logout_view,
    deletar_usuario_view
)

urlpatterns = [
    path("token/refresh/", TokenRefreshCookieView.as_view(), name="token_refresh"),
    path("login/", login_view, name="login_usuario"),
    path("logout/", logout_view, name="logout_usuario"),
    path("dados/", dados_usuario_view, name="dados_usuario"),
    path("cadastrar/", cadastro_usuario_view, name="cadastrar_usuario"),
    path("atualizar-cadastro/", atualizacao_cadastro_usuario_view, name="atualizar_cadastro_usuario"),

    path("alterar-senha/", alterar_senha_view, name="alterar-senha"),
    path("password-reset/", password_reset_request_view, name="password_reset"),
    path("password-reset-confirm/<uidb64>/<token>/", password_reset_confirm_view, name="password_reset_confirm"),

    path("deletar-conta/", deletar_usuario_view, name="deletar_usuario"),
]
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from core.views import cadastro_usuario_view, atualizacao_cadastro_usuario_view, login_view, dados_usuario_view, logout_view


urlpatterns = [
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("login/", login_view, name="login_usuario"),
    path("logout/", logout_view, name="logout_usuario"),
    path("dados/", dados_usuario_view, name="dados_usuario"),
    path("cadastrar/", cadastro_usuario_view, name="cadastrar_usuario"),
    path("atualizar-cadastro/", atualizacao_cadastro_usuario_view, name="atualizar_cadastro_usuario"),
]
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from core.views import cadastro_usuario_view, atualizacao_cadastro_usuario_view, login_view


urlpatterns = [
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("cadastrar/", cadastro_usuario_view, name="cadastrar_usuario"),
    path("login/", login_view, name="login_usuario"),
    path("atualizar-cadastro/", atualizacao_cadastro_usuario_view, name="atualizar_cadastro_usuario"),
]
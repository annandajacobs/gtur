from django.urls import path

from core.views import cadastro_usuario_view, atualizacao_cadastro_usuario_view, login_view


urlpatterns = [
    path("cadastrar/", cadastro_usuario_view, name="cadastrar_usuario"),
    path("login/", login_view, name="login_usuario"),
    path("atualizar-cadastro/", atualizacao_cadastro_usuario_view, name="atualizar_cadastro_usuario"),
]
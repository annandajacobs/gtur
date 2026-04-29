from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('auth/login/', views.login_usuario, name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Usuários
    path('usuarios/login/', views.login_usuario, name='login_usuario'),
    path('usuarios/', views.criar_usuario, name='criar_usuario'),
    path('usuarios/listar/', views.listar_usuarios, name='listar_usuarios'),
    path('usuarios/<int:id>/', views.buscar_usuario_por_id, name='buscar_usuario'),
    path('usuarios/<int:id>/atualizar/', views.atualizar_usuario, name='atualizar_usuario'),
    path('usuarios/<int:id>/deletar/', views.deletar_usuario, name='deletar_usuario'),

    # Categorias
    path('categorias/', views.get_categorias, name='categorias'),

    # Lugares
    path('lugares/', views.listar_lugares, name='lugares'),
    path('lugares/<int:id>/', views.buscar_lugar_por_id, name='lugar_por_id'),
    path('lugares/categoria/<int:id>/', views.listar_lugares_por_categoria, name='lugares_por_categoria'),

    # Passeios
    path('passeios/', views.get_passeios, name='passeios'),
    path('passeios/criar/', views.criar_passeio, name='criar_passeio'),
    path('passeios/<int:id>/', views.get_passeio_by_id, name='passeio_por_id'),
    path('passeios/<int:id>/atualizar/', views.atualizar_passeio, name='atualizar_passeio'),
    path('passeios/<int:id>/deletar/', views.deletar_passeio, name='deletar_passeio'),
    path('passeios/categoria/<int:categoria_id>/', views.get_passeios_por_categoria, name='passeios_por_categoria'),

    # Favoritos
    path('favoritos/', views.get_favoritos, name='favoritos'),
    path('favoritos/add/', views.add_favorito, name='add_favorito'),
    path('favoritos/remove/', views.remove_favorito, name='remove_favorito'),

    # Tábua de maré
    path('mare/', views.get_tide_info, name='mare'),

    # Avaliações dos passeios da empresa
    path('avaliacoes-passeio/', views.get_avaliacoes_passeios, name='avaliacoes_passeios'),
]

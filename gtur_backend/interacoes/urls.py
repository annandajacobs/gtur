from django.urls import path

from interacoes.views import (
    listar_favoritos_lugar_view,
    favoritar_lugar_view,
    desfavoritar_lugar_view,
    
    listar_favoritos_passeio_view,
    favoritar_passeio_view,
    desfavoritar_passeio_view,
    
    listar_avaliacoes_lugar_view,
    criar_avaliacao_lugar_view,
    listar_avaliacoes_lugar_usuario_view,
    
    listar_avaliacoes_passeio_view,
    criar_avaliacao_passeio_view,
    listar_avaliacoes_passeio_usuario_view,
    avaliacoes_destaque_view,
)


urlpatterns = [
    path("favoritos/lugares/", listar_favoritos_lugar_view, name="listar_favoritos_lugar"),
    path("favoritos/lugares/<int:lugar_id>/adicionar/", favoritar_lugar_view, name="favoritar_lugar"),
    path("favoritos/lugares/<int:lugar_id>/remover/", desfavoritar_lugar_view, name="desfavoritar_lugar"),
    
    path("favoritos/passeios/", listar_favoritos_passeio_view, name="listar_favoritos_passeio"),
    path("favoritos/passeios/<int:passeio_id>/adicionar/", favoritar_passeio_view, name="favoritar_passeio"),
    path("favoritos/passeios/<int:passeio_id>/remover/", desfavoritar_passeio_view, name="desfavoritar_passeio"),
    
    path("avaliacoes/lugares/<int:lugar_id>/", listar_avaliacoes_lugar_view, name="listar_avaliacoes_lugar"),
    path("avaliacoes/lugares/criar/", criar_avaliacao_lugar_view, name="criar_avaliacao_lugar"),
    path("avaliacoes/lugares/minhas/", listar_avaliacoes_lugar_usuario_view, name="listar_avaliacoes_lugar_usuario"),
    
    path("avaliacoes/passeios/destaques/", avaliacoes_destaque_view, name="avaliacoes_destaque"),
    path("avaliacoes/passeios/<int:passeio_id>/", listar_avaliacoes_passeio_view, name="listar_avaliacoes_passeio"),
    path("avaliacoes/passeios/criar/", criar_avaliacao_passeio_view, name="criar_avaliacao_passeio"),
    path("avaliacoes/passeios/minhas/", listar_avaliacoes_passeio_usuario_view, name="listar_avaliacoes_passeio_usuario"),
]
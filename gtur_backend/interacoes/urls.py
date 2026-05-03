from django.urls import path

from interacoes.views import (
    listar_favoritos_lugar_view,
    favoritar_lugar_view,
    desfavoritar_lugar_view,
    listar_favoritos_passeio_view,
    favoritar_passeio_view,
    desfavoritar_passeio_view,
)


urlpatterns = [
    path("favoritos/lugares/", listar_favoritos_lugar_view, name="listar_favoritos_lugar"),
    path("favoritos/lugares/<int:lugar_id>/", favoritar_lugar_view, name="favoritar_lugar"),
    path("favoritos/lugares/<int:lugar_id>/remover/", desfavoritar_lugar_view, name="desfavoritar_lugar"),
    
    path("favoritos/passeios/", listar_favoritos_passeio_view, name="listar_favoritos_passeio"),
    path("favoritos/passeios/<int:passeio_id>/", favoritar_passeio_view, name="favoritar_passeio"),
    path("favoritos/passeios/<int:passeio_id>/remover/", desfavoritar_passeio_view, name="desfavoritar_passeio"),
]
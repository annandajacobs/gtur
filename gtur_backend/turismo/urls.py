from django.urls import path

from turismo.views import listar_passeios_por_categoria_view, listar_passeios_view, buscar_passeio_por_id_view, buscar_info_mare


urlpatterns = [
    path("passeios/", listar_passeios_view, name="listar_passeios"),
    path("passeios/<int:passeio_id>/", buscar_passeio_por_id_view, name="buscar_passeio_por_id"),
    path("passeios/categoria/<int:categoria_id>/", listar_passeios_por_categoria_view, name="listar_passeios_por_categoria"),
    
    path("mare/", buscar_info_mare, name="buscar_info_mare"),
]
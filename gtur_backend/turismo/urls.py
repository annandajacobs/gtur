from django.urls import path

from turismo.views import (
    listar_passeios_por_categoria_view,
    listar_passeios_view,
    buscar_passeio_por_id_view,
    
    buscar_info_mare,
    
    listar_lugares_view,
    listar_lugares_por_categoria_view,
    buscar_lugar_por_id_view,
    
    listar_categorias_view,
    
    listar_combos_view,
    buscar_combo_por_id_view,

    sugestao_view,
    assistente_view,
)


urlpatterns = [
    path("passeios/", listar_passeios_view, name="listar_passeios"),
    path("passeios/<int:passeio_id>/", buscar_passeio_por_id_view, name="buscar_passeio_por_id"),
    path("passeios/categoria/<int:categoria_id>/", listar_passeios_por_categoria_view, name="listar_passeios_por_categoria"),
    
    path("mare/", buscar_info_mare, name="buscar_info_mare"),
    
    path("lugares/", listar_lugares_view, name="listar_lugares"),
    path("lugares/<int:lugar_id>/", buscar_lugar_por_id_view, name="buscar_lugar_por_id"),
    path("lugares/categoria/<int:categoria_id>/", listar_lugares_por_categoria_view, name="listar_lugares_por_categoria"),
    
    path("categorias/", listar_categorias_view, name="listar_categorias"),
    
    path("combos/", listar_combos_view, name="listar_combos"),
    path("combos/<int:combo_id>/", buscar_combo_por_id_view, name="buscar_combo_por_id"),

    path('sugestoes/', sugestao_view, name='sugestoes'),
    path('assistente/', assistente_view, name='assistente'),
]
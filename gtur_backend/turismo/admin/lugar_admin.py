from django.contrib import admin

from turismo.models import Lugar


@admin.register(Lugar)
class LugarAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "nome",
        "categoria",
        "latitude",
        "longitude",
    ]

    search_fields = [
        "nome",
        "descricao",
        "endereco",
    ]

    list_filter = [
        "categoria",
    ]

    autocomplete_fields = [
        "categoria",
    ]

    ordering = [
        "nome",
    ]
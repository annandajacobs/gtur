from django.contrib import admin
from turismo.models import Lugar, FotoLugar


class FotoLugarInline(admin.TabularInline):
    model = FotoLugar
    extra = 1
    fields = ["imagem"]
    readonly_fields = ["criado_em"]


@admin.register(Lugar)
class LugarAdmin(admin.ModelAdmin):
    list_select_related = ["categoria"]

    list_display = [
        "id",
        "nome",
        "categoria",
        "latitude",
        "longitude",
    ]

    list_display_links = [
        "id",
        "nome",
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

    inlines = [FotoLugarInline]

    fieldsets = (
        ("Informações Básicas", {
            "fields": (
                "nome",
                "categoria",
                "descricao",
            )
        }),
        ("Localização", {
            "fields": (
                "endereco",
                "latitude",
                "longitude",
            )
        }),
    )
from django.contrib import admin

from turismo.models import Passeio


@admin.register(Passeio)
class PasseioAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "nome",
        "categoria",
        "lugar",
        "preco",
        "ativo",
        "criado_em",
    ]

    list_display_links = [
        "id",
        "nome",
    ]

    list_filter = [
        "ativo",
        "categoria",
        "lugar",
        "criado_em",
    ]

    search_fields = [
        "nome",
        "descricao",
        "categoria__nome",
        "lugar__nome",
    ]

    autocomplete_fields = [
        "categoria",
        "lugar",
    ]

    readonly_fields = [
        "criado_em",
    ]

    ordering = [
        "-id",
    ]

    fieldsets = (
        ("Dados do passeio", {
            "fields": (
                "nome",
                "descricao",
                "preco",
                "ativo",
            )
        }),
        ("Relacionamentos", {
            "fields": (
                "categoria",
                "lugar",
            )
        }),
        ("Datas", {
            "fields": (
                "criado_em",
            )
        }),
    )
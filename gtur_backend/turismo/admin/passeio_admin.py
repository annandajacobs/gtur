from django.contrib import admin
from turismo.models import Passeio, FotoPasseio


class FotoPasseioInline(admin.TabularInline):
    model = FotoPasseio
    extra = 1
    fields = ["imagem"]
    readonly_fields = ["criado_em"]


@admin.register(Passeio)
class PasseioAdmin(admin.ModelAdmin):
    list_select_related = ["categoria", "lugar"]

    list_display = [
        "nome",
        "categoria",
        "lugar",
        "preco",
        "ativo",
        "criado_em",
    ]

    list_display_links = [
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
        "atualizado_em",
    ]

    ordering = [
    "-criado_em",
    ]

    inlines = [FotoPasseioInline]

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
                "atualizado_em",
            )
        }),
    )
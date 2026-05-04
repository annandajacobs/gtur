from django.contrib import admin
from django.db.models import Count

from turismo.models import Combo


@admin.register(Combo)
class ComboAdmin(admin.ModelAdmin):
    list_display = [
        "nome",
        "ativo",
        "total_passeios",
        "preco_original",
        "criado_em",
    ]

    list_filter = [
        "ativo",
        "criado_em",
    ]

    search_fields = [
        "nome",
    ]

    ordering = [
        "-criado_em",
    ]

    autocomplete_fields = [
        "passeios",
    ]

    readonly_fields = [
        "criado_em",
        "atualizado_em",
        "preco_original",
    ]
    
    fieldsets = (
        ("Dados do combo", {
            "fields": (
                "nome",
                "descricao",
                "ativo",
                "passeios",
                "preco_original",
            )
        }),
        ("Datas", {
            "fields": (
                "criado_em",
                "atualizado_em",
            )
        }),
    )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .prefetch_related("passeios")
            .annotate(total_passeios_count=Count("passeios"))
        )

    def total_passeios(self, obj):
        return obj.total_passeios_count

    total_passeios.short_description = "Qtd. Passeios"
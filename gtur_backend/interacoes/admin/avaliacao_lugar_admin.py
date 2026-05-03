from django.contrib import admin

from interacoes.models import AvaliacaoLugar


@admin.register(AvaliacaoLugar)
class AvaliacaoLugarAdmin(admin.ModelAdmin):
    list_display = (
        "usuario",
        "lugar",
        "nota",
        "seguranca",
        "acessibilidade",
        "limpeza",
        "custo_beneficio",
        "criado_em",
    )
    search_fields = (
        "usuario__email",
        "usuario__first_name",
        "usuario__last_name",
        "lugar__nome",
        "comentario",
    )
    list_filter = (
        "nota",
        "seguranca",
        "acessibilidade",
        "limpeza",
        "custo_beneficio",
        "criado_em",
    )
    ordering = ("-criado_em",)
    list_select_related = ("usuario", "lugar")

    readonly_fields = (
        "usuario",
        "lugar",
        "nota",
        "comentario",
        "seguranca",
        "acessibilidade",
        "limpeza",
        "custo_beneficio",
        "criado_em",
        "atualizado_em",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return True
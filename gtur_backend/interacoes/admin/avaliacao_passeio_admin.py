from django.contrib import admin

from interacoes.models import AvaliacaoPasseio


@admin.register(AvaliacaoPasseio)
class AvaliacaoPasseioAdmin(admin.ModelAdmin):
    list_display = (
        "usuario",
        "passeio",
        "nota",
        "criado_em",
    )
    search_fields = (
        "usuario__email",
        "usuario__first_name",
        "usuario__last_name",
        "passeio__nome",
        "comentario",
    )
    list_filter = (
        "nota",
        "criado_em",
    )
    ordering = ("-criado_em",)
    list_select_related = ("usuario", "passeio")

    readonly_fields = (
        "usuario",
        "passeio",
        "nota",
        "comentario",
        "criado_em",
        "atualizado_em",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return True
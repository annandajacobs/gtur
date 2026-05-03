from django.contrib import admin

from interacoes.models import FavoritoPasseio


@admin.register(FavoritoPasseio)
class FavoritoPasseioAdmin(admin.ModelAdmin):
    list_display = ("usuario", "passeio", "criado_em")
    search_fields = ("usuario__email", "passeio__nome")
    list_filter = ("criado_em",)
    ordering = ("-criado_em",)
    list_select_related = ("usuario", "passeio")

    readonly_fields = ("usuario", "passeio", "criado_em")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
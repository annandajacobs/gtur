from django.contrib import admin

from interacoes.models import FavoritoLugar


@admin.register(FavoritoLugar)
class FavoritoLugarAdmin(admin.ModelAdmin):
    list_display = ("usuario", "lugar", "criado_em")
    search_fields = ("usuario__email", "lugar__nome")
    list_filter = ("criado_em",)
    ordering = ("-criado_em",)
    list_select_related = ("usuario", "lugar")

    readonly_fields = ("usuario", "lugar", "criado_em")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
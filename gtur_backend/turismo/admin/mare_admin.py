from django.contrib import admin

from turismo.models import Mare


@admin.register(Mare)
class MareAdmin(admin.ModelAdmin):
    list_display = ["data", "hora", "tipo", "altura", "porto"]
    list_filter = ["porto", "tipo"]
    date_hierarchy = "data"
    ordering = ["data", "hora"]
    readonly_fields = ["importado_em"]

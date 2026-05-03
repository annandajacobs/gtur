from django.contrib import admin

from turismo.models import Categoria, Lugar


class LugarInline(admin.TabularInline):
    model = Lugar
    extra = 0
    show_change_link = True

    fields = [
        "nome",
        "endereco",
        "latitude",
        "longitude",
    ]


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "nome",
    ]

    search_fields = [
        "nome",
    ]

    ordering = [
        "nome",
    ]

    inlines = [
        LugarInline,
    ]
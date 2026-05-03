from django.contrib import admin
from django_daisy.mixins import NavTabMixin

from turismo.models import Promocao, PromocaoPasseio


class PromocaoPasseioInline(admin.TabularInline, NavTabMixin):
    model = PromocaoPasseio
    extra = 1

    autocomplete_fields = [
        "passeio",
    ]

    fields = [
        "passeio",
        "tipo_desconto",
        "valor_desconto",
        "criado_em",
    ]

    readonly_fields = [
        "criado_em",
    ]

    verbose_name = "Passeio"
    verbose_name_plural = "Passeios da promoção"


@admin.register(Promocao)
class PromocaoAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "nome",
        "data_inicio",
        "data_fim",
        "ativo",
        "criado_em",
    ]

    list_filter = [
        "ativo",
        "data_inicio",
        "data_fim",
    ]

    search_fields = [
        "nome",
        "descricao",
    ]

    readonly_fields = [
        "criado_em",
    ]

    ordering = [
        "-criado_em",
    ]

    inlines = [
        PromocaoPasseioInline,
    ]
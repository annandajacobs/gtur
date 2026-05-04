from django.contrib import admin
from django_daisy.mixins import NavTabMixin

from turismo.models import Promocao, PromocaoCombo, PromocaoPasseio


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
        "atualizado_em",
    ]

    readonly_fields = [
        "criado_em",
        "atualizado_em",
    ]

    verbose_name = "Passeio"
    verbose_name_plural = "Passeios da promoção"


class PromocaoComboInline(admin.TabularInline, NavTabMixin):
    model = PromocaoCombo
    extra = 1

    autocomplete_fields = [
        "combo",
    ]

    fields = [
        "combo",
        "tipo_desconto",
        "valor_desconto",
        "criado_em",
        "atualizado_em",
    ]

    readonly_fields = [
        "criado_em",
        "atualizado_em",
    ]

    verbose_name = "Combo"
    verbose_name_plural = "Combos da promoção"


@admin.register(Promocao)
class PromocaoAdmin(admin.ModelAdmin):
    list_display = [
        "nome",
        "tipo",
        "data_inicio",
        "data_fim",
        "ativo",
        "criado_em",
    ]

    list_filter = [
        "tipo",
        "ativo",
        "data_inicio",
        "data_fim",
    ]

    search_fields = [
        "nome",
    ]

    fields = [
        "nome",
        "tipo",
        "ativo",
        "data_inicio",
        "data_fim",
        "criado_em",
        "atualizado_em",
    ]

    readonly_fields = [
        "criado_em",
        "atualizado_em",
    ]

    ordering = [
        "-criado_em",
    ]

    # garante que o "tipo" seja somente leitura depois que a promoção for criada, para evitar inconsistências
    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))

        if obj:
            readonly_fields.append("tipo")

        return readonly_fields

    # mostra o inline de acordo com o tipo da promoção
    def get_inlines(self, request, obj=None):
        if not obj:
            return []

        if obj.tipo == Promocao.TipoPromocao.PASSEIO:
            return [PromocaoPasseioInline]

        if obj.tipo == Promocao.TipoPromocao.COMBO:
            return [PromocaoComboInline]

        return []
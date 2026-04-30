from django.contrib import admin
from django.utils.html import format_html
from .models import AvaliacaoPasseio, Passeio, Foto, Promocao, PromocaoPasseio, Lugar  # importe o model

admin.site.register(AvaliacaoPasseio)
admin.site.register(Lugar)

class FotoInline(admin.TabularInline):
    model = Foto
    extra = 1
    readonly_fields = ['preview']

    def preview(self, obj):
        if obj.imagem:
            return format_html('<img src="{}" width="100" />', obj.imagem.url)
        return "-"
    
    preview.short_description = "Preview"


@admin.register(Passeio)
class PasseioAdmin(admin.ModelAdmin):
    list_display = ('nome', 'preco', 'status', 'categoria', 'lugar', 'criado_em')
    list_filter = ('status', 'categoria')
    search_fields = ('nome', 'descricao')
    inlines = [FotoInline]


@admin.register(Foto)
class FotoAdmin(admin.ModelAdmin):
    list_display = ('id', 'passeio', 'lugar', 'preview', 'criado_em')
    readonly_fields = ['preview']

    def preview(self, obj):
        if obj.imagem:
            return format_html('<img src="{}" width="100" />', obj.imagem.url)
        return "-"
    
    preview.short_description = "Preview"


class PromocaoPasseioInline(admin.TabularInline):
    model = PromocaoPasseio
    extra = 1


@admin.register(Promocao)
class PromocaoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'data_inicio', 'data_fim')
    inlines = [PromocaoPasseioInline]
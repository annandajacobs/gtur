from django.contrib import admin

from turismo.models import ConversaAssistente


@admin.register(ConversaAssistente)
class ConversaAssistenteAdmin(admin.ModelAdmin):
    list_display = ["id", "mensagens_do_usuario", "tokens_entrada", "tokens_saida", "modelo", "atualizado_em"]
    list_filter = ["modelo"]
    date_hierarchy = "atualizado_em"
    readonly_fields = [f.name for f in ConversaAssistente._meta.fields]

    def has_add_permission(self, request):
        return False

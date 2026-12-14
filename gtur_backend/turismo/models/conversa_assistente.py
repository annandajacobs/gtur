import uuid

from django.db import models


class ConversaAssistente(models.Model):
    """Uma conversa com o assistente de passeios, com o histórico e o consumo de tokens."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    historico = models.JSONField(
        verbose_name="Histórico",
        default=list,
        help_text="Mensagens no formato do provedor do modelo, como o llm.py as guarda.",
    )

    mensagens_do_usuario = models.PositiveIntegerField(
        verbose_name="Mensagens do usuário",
        default=0,
    )

    tokens_entrada = models.PositiveIntegerField(
        verbose_name="Tokens de entrada",
        default=0,
    )

    tokens_saida = models.PositiveIntegerField(
        verbose_name="Tokens de saída",
        default=0,
    )

    modelo = models.CharField(
        verbose_name="Modelo",
        max_length=100,
        blank=True,
    )

    criado_em = models.DateTimeField(
        verbose_name="Criado em",
        auto_now_add=True,
    )

    atualizado_em = models.DateTimeField(
        verbose_name="Atualizado em",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Conversa com o assistente"
        verbose_name_plural = "Conversas com o assistente"
        ordering = ["-atualizado_em"]

    def __str__(self):
        return f"Conversa {self.id} ({self.mensagens_do_usuario} mensagens)"

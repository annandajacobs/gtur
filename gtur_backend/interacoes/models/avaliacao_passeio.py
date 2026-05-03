from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class AvaliacaoPasseio(models.Model):
    usuario = models.ForeignKey(
        "core.Usuario",
        verbose_name="Avaliado por",
        on_delete=models.CASCADE,
        related_name="avaliacoes_passeios",
    )

    passeio = models.ForeignKey(
        "turismo.Passeio",
        verbose_name="Passeio",
        on_delete=models.CASCADE,
        related_name="avaliacoes",
    )

    nota = models.PositiveSmallIntegerField(
        verbose_name="Nota",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    comentario = models.TextField(
        verbose_name="Comentário",
        null=True,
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
        verbose_name = "Avaliação de passeio"
        verbose_name_plural = "Avaliações de passeios"
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "passeio"],
                name="usuario_passeio_avaliacao_unica",
            )
        ]

    def __str__(self):
        return f"{self.usuario} avaliou {self.passeio} com nota {self.nota}"
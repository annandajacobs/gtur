from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class AvaliacaoLugar(models.Model):
    usuario = models.ForeignKey(
        "core.Usuario",
        verbose_name="Avaliado por",
        on_delete=models.CASCADE,
        related_name="avaliacoes_lugares",
    )

    lugar = models.ForeignKey(
        "turismo.Lugar",
        verbose_name="Lugar",
        on_delete=models.CASCADE,
        related_name="avaliacoes",
    )

    nota = models.PositiveSmallIntegerField(
        verbose_name="Nota geral",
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

    seguranca = models.PositiveSmallIntegerField(
        verbose_name="Segurança",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    acessibilidade = models.PositiveSmallIntegerField(
        verbose_name="Acessibilidade",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    limpeza = models.PositiveSmallIntegerField(
        verbose_name="Limpeza",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    custo_beneficio = models.PositiveSmallIntegerField(
        verbose_name="Custo-benefício",
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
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
        verbose_name = "Avaliação de lugar"
        verbose_name_plural = "Avaliações de lugares"
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "lugar"],
                name="usuario_lugar_avaliacao_unica",
            )
        ]

    def __str__(self):
        return f"{self.usuario} avaliou {self.lugar} com nota {self.nota}"
from django.core.exceptions import ValidationError
from django.db import models


class Promocao(models.Model):
    class TipoPromocao(models.TextChoices):
        PASSEIO = "passeio", "Passeio"
        COMBO = "combo", "Combo"

    nome = models.CharField(
        verbose_name="Nome",
        max_length=255,
    )

    tipo = models.CharField(
        verbose_name="Tipo",
        max_length=10,
        choices=TipoPromocao.choices,
    )

    ativo = models.BooleanField(
        verbose_name="Ativa",
        default=True,
    )

    data_inicio = models.DateTimeField(
        verbose_name="Data de início",
    )

    data_fim = models.DateTimeField(
        verbose_name="Data de término",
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
        verbose_name = "Promoção"
        verbose_name_plural = "Promoções"
        ordering = ["-data_inicio"]

    def __str__(self):
        return self.nome

    def clean(self):
        super().clean()

        if self.data_inicio and self.data_fim:
            if self.data_inicio > self.data_fim:
                raise ValidationError({
                    "data_fim": "A data de término não pode ser anterior à data de início."
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
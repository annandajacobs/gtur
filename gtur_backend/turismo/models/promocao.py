from django.core.exceptions import ValidationError
from django.db import models


class Promocao(models.Model):
    nome = models.CharField(
        verbose_name="Nome",
        max_length=255,
        null=False,
        blank=False,
    )

    descricao = models.TextField(
        verbose_name="Descrição",
        null=False,
        blank=False,
    )

    data_inicio = models.DateTimeField(
        verbose_name="Data de início",
        null=False,
        blank=False,
    )

    data_fim = models.DateTimeField(
        verbose_name="Data de término",
        null=False,
        blank=False,
    )

    ativo = models.BooleanField(
        verbose_name="Ativo",
        default=True,
    )

    criado_em = models.DateTimeField(
        verbose_name="Criado em",
        auto_now_add=True,
    )

    passeios = models.ManyToManyField(
        "turismo.Passeio",
        verbose_name="Passeios",
        through="turismo.PromocaoPasseio",
        related_name="promocoes",
        blank=True,
    )

    class Meta:
        verbose_name = "Promoção"
        verbose_name_plural = "Promoções"
        ordering = ["-criado_em"]

    def __str__(self):
        return self.nome
    
    def clean(self):
        super().clean()
        if self.data_inicio and self.data_fim:
            if self.data_inicio > self.data_fim:
                raise ValidationError({
                    'data_fim': "A data de término não pode ser anterior à data de início."
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


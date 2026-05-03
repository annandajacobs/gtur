from django.db import models


class Passeio(models.Model):
    nome = models.CharField(
        max_length=255,
        null=False,
        blank=False,
    )

    descricao = models.TextField(
        null=False,
        blank=False,
    )

    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=False,
        blank=False,
    )

    ativo = models.BooleanField(
        default=True,
    )

    categoria = models.ForeignKey(
        "turismo.Categoria",
        on_delete=models.PROTECT,
        related_name="passeios",
        null=False,
        blank=False,
    )

    lugar = models.ForeignKey(
        "turismo.Lugar",
        on_delete=models.CASCADE,
        null=False,
        blank=False,
        related_name="passeios",
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
    )
    
    atualizado_em = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Passeio"
        verbose_name_plural = "Passeios"
        ordering = ["-id"]

    def __str__(self):
        return self.nome
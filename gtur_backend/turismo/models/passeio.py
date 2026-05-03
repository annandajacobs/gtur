from django.db import models


class Passeio(models.Model):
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

    preco = models.DecimalField(
        verbose_name="Preço",
        max_digits=10,
        decimal_places=2,
        null=False,
        blank=False,
    )

    ativo = models.BooleanField(
        verbose_name="Ativo",
        default=True,
    )

    categoria = models.ForeignKey(
        "turismo.Categoria",
        verbose_name="Categoria",
        on_delete=models.PROTECT,
        related_name="passeios",
        null=False,
        blank=False,
    )

    lugar = models.ForeignKey(
        "turismo.Lugar",
        verbose_name="Lugar",
        on_delete=models.CASCADE,
        null=False,
        blank=False,
        related_name="passeios",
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
        verbose_name = "Passeio"
        verbose_name_plural = "Passeios"
        ordering = ["-id"]

    def __str__(self):
        return self.nome
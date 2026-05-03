from django.db import models


class Lugar(models.Model):
    nome = models.CharField(
        max_length=255,
        null=False,
        blank=False
    )

    descricao = models.TextField(
        null=False,
        blank=False
    )

    endereco = models.CharField(
        max_length=500,
        null=False,
        blank=False,
        default=''
    )

    latitude = models.FloatField(
        null=False,
        blank=False
    )

    longitude = models.FloatField(
        null=False,
        blank=False
    )

    categoria = models.ForeignKey(
        'turismo.Categoria',
        on_delete=models.PROTECT,
        related_name='lugares',
        null=False,
        blank=False
    )
    
    criado_em = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Lugar"
        verbose_name_plural = "Lugares"
        ordering = ['nome']

    def __str__(self):
        return self.nome
from django.db import models


class Lugar(models.Model):
    nome = models.CharField(
        verbose_name="Nome",
        max_length=255,
        null=False,
        blank=False
    )

    descricao = models.TextField(
        verbose_name="Descrição",
        null=False,
        blank=False
    )

    endereco = models.CharField(
        verbose_name="Endereço",
        max_length=500,
        null=False,
        blank=False,
        default=''
    )

    latitude = models.FloatField(
        verbose_name="Latitude",
        null=False,
        blank=False
    )

    longitude = models.FloatField(
        verbose_name="Longitude",
        null=False,
        blank=False
    )

    categoria = models.ForeignKey(
        'turismo.Categoria',
        verbose_name="Categoria",
        on_delete=models.PROTECT,
        related_name='lugares',
        null=False,
        blank=False
    )
    
    criado_em = models.DateTimeField(
        verbose_name="Criado em",
        auto_now_add=True
    )


    class Meta:
        verbose_name = "Lugar"
        verbose_name_plural = "Lugares"
        ordering = ['nome']

    def __str__(self):
        return self.nome
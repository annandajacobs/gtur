from django.db import models


class Categoria(models.Model):
    nome = models.CharField(
        max_length=255,
        unique=True,
        null=False,
        blank=False
    )

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ['nome']

    def __str__(self):
        return self.nome
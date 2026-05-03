from django.db import models


class Categoria(models.Model):
    nome = models.CharField(
        verbose_name="Nome",
        max_length=255,
        unique=True,
        null=False,
        blank=False
    )
    
    criado_em = models.DateTimeField(
        verbose_name="Criado em",
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ['nome']

    def __str__(self):
        return self.nome
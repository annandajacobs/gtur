from django.db import models


class FavoritoLugar(models.Model):
    usuario = models.ForeignKey(
        "core.Usuario",
        verbose_name="Favoritado por",
        on_delete=models.CASCADE,
        related_name="lugares_favoritos",
    )

    lugar = models.ForeignKey(
        "turismo.Lugar",
        verbose_name="Lugar",
        on_delete=models.CASCADE,
        related_name="favoritado_por",
    )

    criado_em = models.DateTimeField(
        verbose_name="Favoritado em",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Favorito de Lugar"
        verbose_name_plural = "Favoritos de Lugares"
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "lugar"],
                name="usuario_lugar_favorito_unico",
            )
        ]

    def __str__(self):
        return f"{self.usuario} favoritou {self.lugar}"
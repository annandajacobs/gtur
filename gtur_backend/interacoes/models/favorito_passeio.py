from django.db import models


class FavoritoPasseio(models.Model):
    usuario = models.ForeignKey(
        "core.Usuario",
        verbose_name="Usuário",
        on_delete=models.CASCADE,
        related_name="passeios_favoritos",
    )

    passeio = models.ForeignKey(
        "turismo.Passeio",
        verbose_name="Passeio",
        on_delete=models.CASCADE,
        related_name="favoritado_por",
    )

    criado_em = models.DateTimeField(
        verbose_name="Favoritado em",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Favorito de Passeio"
        verbose_name_plural = "Favoritos de Passeios"
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "passeio"],
                name="usuario_passeio_favorito_unico",
            )
        ]

    def __str__(self):
        return f"{self.usuario} favoritou {self.passeio}"
from django.db import models

from core.utils.upload_paths import caminho_foto_lugar


class FotoLugar(models.Model):
    imagem = models.ImageField(
        upload_to=caminho_foto_lugar,
        null=False,
        blank=False,
    )

    lugar = models.ForeignKey(
        "turismo.Lugar",
        on_delete=models.CASCADE,
        related_name="fotos",
        null=False,
        blank=False,
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Foto do lugar"
        verbose_name_plural = "Fotos dos lugares"
        ordering = ["-criado_em"]

    def __str__(self):
        return f"Foto do lugar: {self.lugar.nome}"
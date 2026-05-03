from django.db import models

from core.utils.upload_paths import caminho_foto_passeio


class FotoPasseio(models.Model):
    imagem = models.ImageField(
        upload_to=caminho_foto_passeio,
        null=False,
        blank=False,
    )

    passeio = models.ForeignKey(
        "turismo.Passeio",
        on_delete=models.CASCADE,
        related_name="fotos",
        null=False,
        blank=False,
    )

    criado_em = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Foto do passeio"
        verbose_name_plural = "Fotos dos passeios"
        ordering = ["-criado_em"]

    def __str__(self):
        return f"Foto do passeio: {self.passeio.nome}"
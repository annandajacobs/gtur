from django.db import models


class Mare(models.Model):
    """Um horário de maré alta ou baixa, vindo da tábua da Marinha (DHN)."""

    class Tipo(models.TextChoices):
        ALTA = "alta", "Alta"
        BAIXA = "baixa", "Baixa"

    porto = models.CharField(
        verbose_name="Porto",
        max_length=10,
        help_text="Código do porto na tábua de marés, ex.: al01 (Porto de Maceió).",
    )

    data = models.DateField(
        verbose_name="Data",
    )

    hora = models.TimeField(
        verbose_name="Hora",
    )

    altura = models.DecimalField(
        verbose_name="Altura (m)",
        max_digits=4,
        decimal_places=2,
    )

    tipo = models.CharField(
        verbose_name="Tipo",
        max_length=5,
        choices=Tipo.choices,
    )

    importado_em = models.DateTimeField(
        verbose_name="Importado em",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Maré"
        verbose_name_plural = "Marés"
        ordering = ["porto", "data", "hora"]
        constraints = [
            models.UniqueConstraint(
                fields=["porto", "data", "hora"],
                name="mare_unica_por_porto_e_horario",
            ),
        ]

    def __str__(self):
        return f"{self.porto} {self.data:%d/%m/%Y} {self.hora:%H:%M} maré {self.tipo} {self.altura} m"

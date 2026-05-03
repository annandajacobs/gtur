from django.core.exceptions import ValidationError
from django.db import models


class PromocaoPasseio(models.Model):
    class TipoDesconto(models.TextChoices):
        PORCENTAGEM = "porcentagem", "Porcentagem (%)"
        FIXO = "fixo", "Valor fixo (R$)"

    passeio = models.ForeignKey(
        "turismo.Passeio",
        verbose_name="Passeio",
        on_delete=models.CASCADE,
        related_name="promocoes_vinculadas",
    )

    promocao = models.ForeignKey(
        "turismo.Promocao",
        verbose_name="Promoção",
        on_delete=models.CASCADE,
        related_name="passeios_vinculados",
    )

    valor_desconto = models.DecimalField(
        verbose_name="Valor do desconto",
        max_digits=10,
        decimal_places=2,
    )

    tipo_desconto = models.CharField(
        verbose_name="Tipo de desconto",
        max_length=15,
        choices=TipoDesconto.choices,
        default=TipoDesconto.PORCENTAGEM,
    )

    criado_em = models.DateTimeField(
        verbose_name="Criado em",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Passeio da promoção"
        verbose_name_plural = "Passeios da promoção"
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["passeio", "promocao"],
                name="unique_passeio_promocao",
            )
        ]

    def __str__(self):
        return f"{self.promocao.nome} - {self.passeio.nome}"


    def clean(self):
        super().clean()

        if self.valor_desconto < 0:
            raise ValidationError(
                {"valor_desconto": "O valor do desconto não pode ser negativo."}
            )

        if self.tipo_desconto == self.TipoDesconto.PORCENTAGEM:
            if self.valor_desconto > 100:
                raise ValidationError(
                    {
                        "valor_desconto": "O desconto em porcentagem não pode ser maior que 100%."
                    }
                )

        elif self.tipo_desconto == self.TipoDesconto.FIXO:
            if self.passeio and self.valor_desconto > self.passeio.preco:
                raise ValidationError(
                    {
                        "valor_desconto": f"O desconto fixo (R$ {self.valor_desconto}) não pode ser maior que o preço do passeio (R$ {self.passeio.preco})."
                    }
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

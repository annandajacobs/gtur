from decimal import Decimal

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
        related_name="descontos_passeios",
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
    )

    criado_em = models.DateTimeField(
        verbose_name="Criado em",
        auto_now_add=True,
    )

    atualizado_em = models.DateTimeField(
        verbose_name="Atualizado em",
        auto_now=True,
    )

    class Meta:
        verbose_name = "Promoção de passeio"
        verbose_name_plural = "Promoções de passeios"
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["passeio", "promocao"],
                name="unique_passeio_promocao",
            )
        ]

    def __str__(self):
        return f"{self.passeio.nome}"

    def clean(self):
        super().clean()

        # Validacao do tipo correto da promoção
        if self.promocao_id:
            if self.promocao.tipo != self.promocao.TipoPromocao.PASSEIO:
                raise ValidationError({
                    "promocao": "Esta promoção não é do tipo passeio."
                })

        # Validacao de valor de desconto válido
        if self.valor_desconto <= 0:
            raise ValidationError({
                "valor_desconto": "O valor do desconto deve ser maior que zero."
            })

        # Validacao de desconto em porcentagem
        if self.tipo_desconto == self.TipoDesconto.PORCENTAGEM:
            if self.valor_desconto > 100:
                raise ValidationError({
                    "valor_desconto": "O desconto em porcentagem não pode ser maior que 100%."
                })

        # Validacao de desconto de valor fixo
        if self.tipo_desconto == self.TipoDesconto.FIXO:
            if self.passeio_id and self.valor_desconto > self.passeio.preco:
                raise ValidationError({
                    "valor_desconto": "O desconto fixo não pode ser maior que o preço do passeio."
                })

        # Validacao de conflito de promoções ativas pra o mesmo passeio
        if self.passeio_id and self.promocao_id:
            conflito = PromocaoPasseio.objects.filter(
                passeio=self.passeio,
                promocao__ativo=True,
                promocao__data_inicio__lte=self.promocao.data_fim,
                promocao__data_fim__gte=self.promocao.data_inicio,
            ).exclude(pk=self.pk)

            if conflito.exists():
                raise ValidationError({
                    "promocao": "Já existe uma promoção ativa para este passeio nesse período."
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def valor_final(self):
        preco = self.passeio.preco

        if self.tipo_desconto == self.TipoDesconto.PORCENTAGEM:
            return preco - (preco * (self.valor_desconto / Decimal("100")))

        if self.tipo_desconto == self.TipoDesconto.FIXO:
            return preco - self.valor_desconto

        return preco

    @property
    def valor_economizado(self):
        return self.passeio.preco - self.valor_final
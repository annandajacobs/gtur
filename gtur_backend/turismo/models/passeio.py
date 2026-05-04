from django.db import models
from django.utils import timezone


class Passeio(models.Model):
    nome = models.CharField(
        verbose_name="Nome",
        max_length=255,
        null=False,
        blank=False,
    )

    descricao = models.TextField(
        verbose_name="Descrição",
        null=False,
        blank=False,
    )

    preco = models.DecimalField(
        verbose_name="Preço",
        max_digits=10,
        decimal_places=2,
        null=False,
        blank=False,
    )

    ativo = models.BooleanField(
        verbose_name="Ativo",
        default=True,
    )

    categoria = models.ForeignKey(
        "turismo.Categoria",
        verbose_name="Categoria",
        on_delete=models.PROTECT,
        related_name="passeios",
        null=False,
        blank=False,
    )

    lugar = models.ForeignKey(
        "turismo.Lugar",
        verbose_name="Lugar",
        on_delete=models.CASCADE,
        related_name="passeios",
        null=False,
        blank=False,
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
        verbose_name = "Passeio"
        verbose_name_plural = "Passeios"
        ordering = ["-id"]

    def __str__(self):
        return self.nome

    @property
    def promocao_ativa(self):
        agora = timezone.now()

        return (
            self.promocoes_vinculadas
            .filter(
                promocao__ativo=True,
                promocao__data_inicio__lte=agora,
                promocao__data_fim__gte=agora,
            )
            .select_related("promocao")
            .order_by("-criado_em")
            .first()
        )

    @property
    def preco_atual(self):
        promocao = self.promocao_ativa

        if promocao:
            return promocao.valor_final

        return self.preco

    @property
    def tem_promocao_ativa(self):
        return self.promocao_ativa is not None
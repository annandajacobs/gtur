from django.db import models
from django.utils import timezone


class Combo(models.Model):
    nome = models.CharField(
        verbose_name="Nome",
        max_length=255,
        null=False,
        blank=False,
    )

    descricao = models.TextField(
        verbose_name="Descrição",
        null=True,
        blank=True,
    )

    passeios = models.ManyToManyField(
        "turismo.Passeio",
        verbose_name="Passeios",
        related_name="combos",
        blank=False,
    )

    ativo = models.BooleanField(
        verbose_name="Ativo",
        default=True,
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
        verbose_name = "Combo"
        verbose_name_plural = "Combos"
        ordering = ["-id"]

    def __str__(self):
        return self.nome

    @property
    def preco_original(self):
        return sum(passeio.preco for passeio in self.passeios.all())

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

        return self.preco_original
    
    @property
    def tem_promocao_ativa(self):
        return self.promocao_ativa is not None
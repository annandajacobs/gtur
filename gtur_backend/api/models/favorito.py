from django.db import models


class FavoritoLugar(models.Model):
    usuario = models.ForeignKey(
        'api.Usuario', on_delete=models.CASCADE, related_name='favoritos_lugar'
    )
    lugar = models.ForeignKey(
        'api.Lugar', on_delete=models.CASCADE, related_name='favoritos'
    )

    class Meta:
        db_table = 'favoritos_lugar'
        unique_together = [['usuario', 'lugar']]


class FavoritoPasseio(models.Model):
    usuario = models.ForeignKey(
        'api.Usuario', on_delete=models.CASCADE, related_name='favoritos_passeio'
    )
    passeio = models.ForeignKey(
        'api.Passeio', on_delete=models.CASCADE, related_name='favoritos'
    )

    class Meta:
        db_table = 'favoritos_passeio'
        unique_together = [['usuario', 'passeio']]


class Avaliacao(models.Model):
    usuario = models.ForeignKey(
        'api.Usuario', on_delete=models.CASCADE, related_name='avaliacoes'
    )
    lugar = models.ForeignKey(
        'api.Lugar', on_delete=models.CASCADE, related_name='avaliacoes'
    )
    nota = models.FloatField()
    comentario = models.TextField(blank=True, null=True)
    data = models.DateTimeField(auto_now_add=True)
    seguranca = models.IntegerField()
    acessibilidade = models.IntegerField()
    limpeza = models.IntegerField()
    custo_beneficio = models.IntegerField()

    class Meta:
        db_table = 'avaliacoes'
        unique_together = [['usuario', 'lugar']]

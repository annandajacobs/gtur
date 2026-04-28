from django.db import models


class Lugar(models.Model):
    nome = models.CharField(max_length=255)
    descricao = models.TextField()
    endereco = models.CharField(max_length=500, blank=True, default='')
    latitude = models.FloatField()
    longitude = models.FloatField()
    categoria = models.ForeignKey(
        'api.Categoria', on_delete=models.CASCADE, related_name='lugares'
    )

    class Meta:
        db_table = 'lugares'

    def __str__(self):
        return self.nome

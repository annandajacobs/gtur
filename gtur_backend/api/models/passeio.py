from django.db import models


class Passeio(models.Model):
    STATUS_CHOICES = [('ativo', 'Ativo'), ('inativo', 'Inativo')]

    nome = models.CharField(max_length=255)
    descricao = models.TextField()
    preco = models.FloatField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ativo')
    categoria = models.ForeignKey(
        'api.Categoria', on_delete=models.CASCADE, related_name='passeios'
    )
    lugar = models.ForeignKey(
        'api.Lugar', on_delete=models.SET_NULL, null=True, blank=True, related_name='passeios'
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'passeios'
        ordering = ['-id']

    def __str__(self):
        return self.nome


class Foto(models.Model):
    caminho = models.CharField(max_length=500)
    lugar = models.ForeignKey(
        'api.Lugar', on_delete=models.CASCADE, null=True, blank=True, related_name='fotos'
    )
    passeio = models.ForeignKey(
        'api.Passeio', on_delete=models.CASCADE, null=True, blank=True, related_name='fotos'
    )

    class Meta:
        db_table = 'fotos'


class Promocao(models.Model):
    nome = models.CharField(max_length=255)
    descricao = models.TextField()
    data_inicio = models.DateTimeField()
    data_fim = models.DateTimeField()
    passeios = models.ManyToManyField(Passeio, through='PromocaoPasseio', related_name='promocoes')

    class Meta:
        db_table = 'promocoes'


class PromocaoPasseio(models.Model):
    passeio = models.ForeignKey(Passeio, on_delete=models.CASCADE)
    promocao = models.ForeignKey(Promocao, on_delete=models.CASCADE)

    class Meta:
        db_table = 'promocoes_passeio'
        unique_together = [['passeio', 'promocao']]

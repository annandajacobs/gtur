from django.db import models

class AvaliacaoPasseio(models.Model):
    passeio = models.ForeignKey(
        'Passeio',
        on_delete=models.CASCADE,
        related_name='avaliacoes_passeio'
    )
    nome = models.CharField(max_length=255)
    texto = models.TextField()
    estrelas = models.IntegerField()
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'avaliacoes_passeio'
        ordering = ['-criado_em']
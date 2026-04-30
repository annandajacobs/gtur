from django.db import models
from django.utils.text import slugify
import uuid

def caminho_foto(instance, filename):
    ext = filename.split('.')[-1]
    nome_arquivo = f"{uuid.uuid4()}.{ext}"

    if instance.passeio:
        return f'passeios/{nome_arquivo}'

    elif instance.lugar:
        nome_slug = slugify(instance.lugar.nome)
        return f'lugares/{nome_slug}-{instance.lugar.id}/{nome_arquivo}'

    return f'outros/{nome_arquivo}'


class Passeio(models.Model):
    STATUS_CHOICES = [('ativo', 'Ativo'), ('inativo', 'Inativo')]

    nome = models.CharField(max_length=255)
    descricao = models.TextField()
    preco = models.FloatField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ativo')

    categoria = models.ForeignKey(
        'api.Categoria',
        on_delete=models.CASCADE,
        related_name='passeios'
    )

    lugar = models.ForeignKey(
        'api.Lugar',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='passeios'
    )

    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'passeios'
        ordering = ['-id']

    def __str__(self):
        return self.nome


class Foto(models.Model):
    imagem = models.ImageField(upload_to=caminho_foto, null=True, blank=True)

    lugar = models.ForeignKey(
        'api.Lugar',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='fotos'
    )

    passeio = models.ForeignKey(
        'api.Passeio',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='fotos'
    )

    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'fotos'

    def save(self, *args, **kwargs):
        if self.lugar and self.passeio:
            raise ValueError("Uma foto não pode estar ligada a lugar e passeio ao mesmo tempo.")
        if not self.lugar and not self.passeio:
            raise ValueError("A foto deve estar ligada a um lugar ou passeio.")
        super().save(*args, **kwargs)

    def __str__(self):
        if self.passeio:
            return f"Foto do passeio: {self.passeio.nome}"
        elif self.lugar:
            return f"Foto do lugar: {self.lugar.nome}"
        return "Foto"


class Promocao(models.Model):
    nome = models.CharField(max_length=255)
    descricao = models.TextField()
    data_inicio = models.DateTimeField()
    data_fim = models.DateTimeField()

    passeios = models.ManyToManyField(
        Passeio,
        through='PromocaoPasseio',
        related_name='promocoes'
    )

    class Meta:
        db_table = 'promocoes'

    def __str__(self):
        return self.nome


class PromocaoPasseio(models.Model):
    passeio = models.ForeignKey(Passeio, on_delete=models.CASCADE)
    promocao = models.ForeignKey(Promocao, on_delete=models.CASCADE)

    class Meta:
        db_table = 'promocoes_passeio'
        unique_together = [['passeio', 'promocao']]
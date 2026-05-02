import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


def upload_usuario_foto(instance, filename):
    """
    Evita sobrescrita de arquivos com mesmo nome.
    """
    ext = filename.split('.')[-1]
    user_id = instance.pk or "novo"
    return f"usuarios/{user_id}/{uuid.uuid4()}.{ext}"


class Usuario(AbstractUser):
    class Meta:
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
        ordering = ["first_name", "last_name", "username"]
        
    telefone = models.CharField(max_length=20, blank=True)
    foto = models.ImageField(
        upload_to=upload_usuario_foto,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.get_full_name() or self.username
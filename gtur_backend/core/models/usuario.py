import uuid
from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


def upload_usuario_foto(instance, filename):
    """
    Evita sobrescrita de arquivos com mesmo nome.
    """
    ext = filename.split('.')[-1]
    user_id = instance.pk or "novo"
    return f"usuarios/{user_id}/{uuid.uuid4()}.{ext}"


class UsuarioManager(UserManager):
    """
    Manager customizado para que o login e a criação de superusuário
    funcionem via e-mail sem exigir o campo username no terminal.
    """
    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("O email é obrigatório")
        email = self.normalize_email(email)
        
        # Sincroniza o username com o email internamente
        user = self.model(email=email, username=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser deve ter is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser deve ter is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


class Usuario(AbstractUser):
    email = models.EmailField(
        "E-mail", 
        unique=True
    )
    
    username = models.CharField(
        "Nome de Usuário", 
        max_length=150, 
        unique=True
    )

    telefone = models.CharField(
        "Telefone", 
        max_length=20,
        blank=True
    )
    
    foto = models.ImageField(
        "Foto",
        upload_to=upload_usuario_foto,
        null=True,
        blank=True
    )

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
        ordering = ["first_name", "last_name", "email"]

    def save(self, *args, **kwargs):
        """
        Garante que o username seja sempre uma cópia do email.
        """
        if self.email:
            self.username = self.email
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_full_name() or self.email
import uuid
from django.utils.text import slugify
from django.core.exceptions import ValidationError


def gerar_nome_arquivo(filename):
    ext = filename.split('.')[-1]
    return f"{uuid.uuid4()}.{ext}"


def caminho_foto_usuario(instance, filename):
    if not instance.pk:
        raise ValidationError("O Usuário precisa ser salvo antes de fazer o upload da foto.")
    
    nome_arquivo = gerar_nome_arquivo(filename)
    return f"usuarios/{instance.pk}/{nome_arquivo}"


def caminho_foto_lugar(instance, filename):
    if not instance.lugar_id:
        raise ValidationError("A foto deve estar vinculada a um Lugar já existente.")
    
    nome_arquivo = gerar_nome_arquivo(filename)
    nome_slug = slugify(instance.lugar.nome)
    return f"lugares/{nome_slug}-{instance.lugar_id}/{nome_arquivo}"


def caminho_foto_passeio(instance, filename):
    if not instance.passeio_id:
        raise ValidationError("A foto deve estar vinculada a um Passeio já existente.")
    
    nome_arquivo = gerar_nome_arquivo(filename)
    return f"passeios/{instance.passeio_id}/{nome_arquivo}"
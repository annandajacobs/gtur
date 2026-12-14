import math

from rest_framework.exceptions import Throttled
from rest_framework.views import exception_handler


def tratar_excecao(exc, context):
    """Igual ao tratamento padrão do DRF, com uma mensagem mais clara quando o limite estoura."""
    response = exception_handler(exc, context)
    if response is not None and isinstance(exc, Throttled):
        minutos = math.ceil(exc.wait / 60) if exc.wait else None
        quando = f" em {minutos} minuto{'s' if minutos != 1 else ''}" if minutos else " mais tarde"
        response.data = {"detail": f"Muitas tentativas. Tente de novo{quando}."}
    return response

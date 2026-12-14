"""Limites contra força bruta e abuso.

Dois tipos de limite:
- por IP, com o throttle do DRF, para as rotas públicas de autenticação;
- por conta, contando só as senhas erradas: segura um ataque a uma conta
  vindo de muitos IPs diferentes, que o limite por IP não pega.
"""
import hashlib
import math

from django.conf import settings
from django.core.cache import cache
from rest_framework.throttling import SimpleRateThrottle


class LimitePorIP(SimpleRateThrottle):
    """Throttle por IP com a taxa lida do settings na hora (dá para mudar nos testes).

    O IP vem de get_ident, que só confia no X-Forwarded-For se NUM_PROXIES estiver
    configurado: sem isso, o cliente poderia trocar o cabeçalho para escapar do limite.
    """

    setting = None

    def get_rate(self):
        return getattr(settings, self.setting)

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class LimiteLogin(LimitePorIP):
    scope = "login"
    setting = "LIMITE_LOGIN_POR_IP"


class LimiteCadastro(LimitePorIP):
    scope = "cadastro"
    setting = "LIMITE_CADASTRO_POR_IP"


class LimiteRecuperacaoSenha(LimitePorIP):
    scope = "recuperacao_senha"
    setting = "LIMITE_RECUPERACAO_SENHA_POR_IP"


# ─── senhas erradas por conta ─────────────────────────────────────────────────

def _chave(email):
    # O e-mail vai como hash: a chave do cache não guarda dado pessoal.
    normalizado = (email or "").strip().lower()
    return "login-falhas:" + hashlib.sha256(normalizado.encode()).hexdigest()


def _bloqueio_segundos():
    return settings.LOGIN_BLOQUEIO_MINUTOS * 60


def conta_bloqueada(email):
    return cache.get(_chave(email), 0) >= settings.LOGIN_FALHAS_POR_CONTA


def registrar_falha(email):
    """Conta uma senha errada. A janela começa na primeira falha e não é renovada
    pelas seguintes, então o bloqueio dura no máximo LOGIN_BLOQUEIO_MINUTOS."""
    chave = _chave(email)
    if not cache.add(chave, 1, _bloqueio_segundos()):
        try:
            cache.incr(chave)
        except ValueError:  # expirou entre o add e o incr
            cache.add(chave, 1, _bloqueio_segundos())


def limpar_falhas(email):
    cache.delete(_chave(email))


def minutos_de_bloqueio():
    return math.ceil(_bloqueio_segundos() / 60)

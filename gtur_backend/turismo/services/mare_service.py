"""Tábua de marés guardada no banco.

A tábua é uma previsão publicada para o ano inteiro, então ela é importada uma vez
(comando `importar_mare`) e lida do banco. A API externa só é consultada para
preencher um mês que ainda não foi importado.
"""

from datetime import date, time
from decimal import Decimal

import requests
from django.conf import settings
from django.core.cache import cache
from django.db import transaction

from turismo.models import Mare

TIMEOUT_SEGUNDOS = 10

# Depois de tentar baixar um mês, espera este tempo antes de tentar de novo,
# para a API fora do ar não deixar cada visita lenta.
ESPERA_ENTRE_TENTATIVAS = 60 * 60


class ErroServicoMare(Exception):
    pass


class LimiteDaApiMare(ErroServicoMare):
    """A API pediu para esperar (HTTP 429) antes da próxima chamada."""

    def __init__(self, espera):
        super().__init__(f"Limite de chamadas da API de marés atingido; aguarde {espera} s.")
        self.espera = espera


def _baixar_mes(porto, mes):
    dias = ",".join(str(dia) for dia in range(1, 32))  # a API ignora dias que o mês não tem
    url = f"{settings.MARE_API_URL}/tabua-mare/{porto}/{mes}/[{dias}]"

    try:
        resposta = requests.get(
            url,
            headers={"Accept": "application/json", "User-Agent": "gtur"},
            timeout=TIMEOUT_SEGUNDOS,
        )
    except requests.RequestException as erro:
        raise ErroServicoMare(f"Falha ao acessar a API de marés: {erro}") from erro

    if resposta.status_code == 429:
        try:
            espera = int(resposta.headers.get("Retry-After", 60))
        except ValueError:
            espera = 60
        raise LimiteDaApiMare(espera)

    if resposta.status_code != 200:
        raise ErroServicoMare(f"A API de marés respondeu {resposta.status_code}.")

    try:
        return resposta.json()["data"][0]
    except (ValueError, KeyError, IndexError, TypeError) as erro:
        raise ErroServicoMare("A API de marés devolveu um formato inesperado.") from erro


def _ler_extremos(tabua, mes):
    """Devolve (data, hora, altura) de cada maré do mês pedido, em ordem.

    A API às vezes repete um dia inteiro; cada horário entra uma vez só.
    """
    alturas = {}
    try:
        ano = int(tabua["year"])
        for m in tabua["months"]:
            if int(m["month"]) != mes:
                continue
            for dia in m["days"]:
                data = date(ano, mes, int(dia["day"]))
                for h in dia["hours"]:
                    alturas.setdefault((data, time.fromisoformat(h["hour"])), Decimal(str(h["level"])))
    except (KeyError, TypeError, ValueError) as erro:
        raise ErroServicoMare("A API de marés devolveu um formato inesperado.") from erro

    return sorted((data, hora, altura) for (data, hora), altura in alturas.items())


def classificar(extremos):
    """Marca cada maré como alta ou baixa comparando com as vizinhas.

    As marés se alternam, mas o dia pode começar por qualquer uma das duas,
    então a posição na lista não basta.
    """
    tipos = []
    for i, (_, _, altura) in enumerate(extremos):
        vizinhas = [extremos[j][2] for j in (i - 1, i + 1) if 0 <= j < len(extremos)]
        media = sum(vizinhas) / len(vizinhas) if vizinhas else altura
        tipos.append(Mare.Tipo.ALTA if altura > media else Mare.Tipo.BAIXA)
    return tipos


def importar_mes(porto, mes):
    """Baixa um mês da API e substitui o que houver dele no banco.

    Devolve (ano, quantidade de marés gravadas).
    """
    extremos = _ler_extremos(_baixar_mes(porto, mes), mes)
    if not extremos:
        raise ErroServicoMare(f"A API de marés não tem dados do porto {porto} para o mês {mes}.")

    ano = extremos[0][0].year
    registros = [
        Mare(porto=porto, data=dia, hora=hora, altura=altura, tipo=tipo)
        for (dia, hora, altura), tipo in zip(extremos, classificar(extremos))
    ]

    with transaction.atomic():
        Mare.objects.filter(porto=porto, data__year=ano, data__month=mes).delete()
        Mare.objects.bulk_create(registros)

    return ano, len(registros)


def mares_do_dia(dia, porto=None):
    """Marés de um dia, lidas do banco.

    Se o mês ainda não foi importado, tenta baixá-lo uma vez por hora.
    Levanta ErroServicoMare se essa tentativa falhar.
    """
    porto = porto or settings.MARE_PORTO_PADRAO
    mares = list(Mare.objects.filter(porto=porto, data=dia))
    if mares:
        return mares

    chave = f"mare:tentativa:{porto}:{dia:%Y-%m}"
    if not cache.add(chave, True, ESPERA_ENTRE_TENTATIVAS):
        return []

    importar_mes(porto, dia.month)
    return list(Mare.objects.filter(porto=porto, data=dia))

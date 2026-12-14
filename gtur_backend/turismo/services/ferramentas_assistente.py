"""Ferramentas do assistente de passeios.

Funções Python comuns, sem nada de LLM: o loop do agente chama `executar(nome, argumentos)`
e devolve o resultado (ou a mensagem do ErroFerramenta) ao modelo.

Tudo que o modelo pode afirmar sobre passeios e preços sai daqui, do banco.
"""

from datetime import date, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from urllib.parse import quote

import jsonschema
from django.conf import settings
from django.db.models import Avg, Count
from django.utils import timezone

from interacoes.models import AvaliacaoPasseio
from turismo.models import Categoria, Mare, Passeio
from turismo.services import sugestao_service
from turismo.services.mare_service import ErroServicoMare, mares_do_dia

LIMITE_PADRAO = 5
LIMITE_MAXIMO = 10
SEMELHANCA_MINIMA = 0.3
TAMANHO_RESUMO = 400
COMENTARIOS_POR_PASSEIO = 3
TAMANHO_COMENTARIO = 300
MAXIMO_DE_PESSOAS = 50
DIAS_DE_ANTECEDENCIA_MAXIMA = 365
# Maré baixa "de dia": quando dá para aproveitar as piscinas naturais.
INICIO_DO_DIA, FIM_DO_DIA = time(5, 0), time(18, 0)
TAMANHO_OBSERVACOES = 500


class ErroFerramenta(Exception):
    """Erro para devolver ao modelo, com uma mensagem que ele consegue usar."""


# ─── auxiliares 

def _reais(valor):
    return float(Decimal(valor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _resumir(texto, tamanho):
    texto = " ".join(texto.split())
    return texto if len(texto) <= tamanho else texto[: tamanho - 1].rstrip() + "…"


def _passeios_ativos():
    return (
        Passeio.objects
        .filter(ativo=True)
        .select_related("categoria", "lugar")
    )


def _passeio_ativo(passeio_id):
    try:
        return _passeios_ativos().get(pk=passeio_id)
    except Passeio.DoesNotExist:
        raise ErroFerramenta(f"Não existe passeio ativo com id {passeio_id}.")


def _preco(passeio):
    """Preço atual (com promoção, se houver) e o preço sem desconto."""
    promocao = passeio.promocao_ativa
    preco = promocao.valor_final if promocao else passeio.preco
    return {
        "preco": _reais(preco),
        "preco_sem_desconto": _reais(passeio.preco) if promocao else None,
        "promocao": (
            {"nome": promocao.promocao.nome, "valida_ate": timezone.localdate(promocao.promocao.data_fim).isoformat()}
            if promocao else None
        ),
    }


def _ler_data(texto):
    try:
        return date.fromisoformat(texto)
    except (TypeError, ValueError):
        raise ErroFerramenta(f"Data inválida: {texto!r}. Use o formato AAAA-MM-DD.")


def _normalizar_categorias(nomes):
    """Aceita o nome da categoria sem diferenciar maiúsculas; recusa nomes que não existem."""
    if not nomes:
        return []
    existentes = {c.lower(): c for c in Categoria.objects.values_list("nome", flat=True)}
    desconhecidas = [n for n in nomes if n.lower() not in existentes]
    if desconhecidas:
        raise ErroFerramenta(
            f"Categoria(s) inexistente(s): {', '.join(desconhecidas)}. "
            f"Use uma destas: {', '.join(sorted(existentes.values()))}."
        )
    return [existentes[n.lower()] for n in nomes]


# ─── ferramentas 

def buscar_passeios(texto=None, preco_max=None, categorias=None, excluir_categorias=None, limite=LIMITE_PADRAO):
    """Passeios ativos que atendem aos filtros, do mais ao menos parecido com o texto."""
    passeios = _passeios_ativos()

    if categorias:
        passeios = passeios.filter(categoria__nome__in=_normalizar_categorias(categorias))
    if excluir_categorias:
        passeios = passeios.exclude(categoria__nome__in=_normalizar_categorias(excluir_categorias))

    candidatos = [(p, _preco(p)) for p in passeios]
    if preco_max is not None:
        candidatos = [(p, preco) for p, preco in candidatos if preco["preco"] <= preco_max]

    aviso = None
    if texto and candidatos:
        notas = sugestao_service.pontuar_semelhanca(texto, [p for p, _ in candidatos])
        ordenados = [c for c, _ in sorted(zip(candidatos, notas), key=lambda item: item[1], reverse=True)]
        parecidos = [c for c, nota in zip(candidatos, notas) if nota >= SEMELHANCA_MINIMA]
        usou_filtros = any(v is not None and v != [] for v in (preco_max, categorias, excluir_categorias))

        if parecidos or not usou_filtros:
            candidatos = [c for c in ordenados if c in parecidos]
        else:
            # Os filtros são regras exatas do usuário: não descarta o que os atende.
            candidatos = ordenados
            aviso = "Nenhum passeio se parece com o texto; estes atendem aos filtros pedidos."
    else:
        candidatos.sort(key=lambda item: item[1]["preco"])

    encontrados = [
        {
            "id": p.id,
            "nome": p.nome,
            "categoria": p.categoria.nome,
            "lugar": p.lugar.nome,
            **preco,
            "resumo": _resumir(p.descricao, TAMANHO_RESUMO),
        }
        for p, preco in candidatos[:limite]
    ]

    resultado = {"passeios": encontrados}
    if aviso:
        resultado["mensagem"] = aviso
    if not encontrados:
        resultado["mensagem"] = "Nenhum passeio ativo atende a esses critérios."
    return resultado


def detalhes_passeio(passeio_id):
    """Dados completos de um passeio ativo, com a nota média e comentários recentes."""
    passeio = _passeio_ativo(passeio_id)
    avaliacoes = AvaliacaoPasseio.objects.filter(passeio=passeio)
    resumo = avaliacoes.aggregate(media=Avg("nota"), total=Count("id"))

    comentarios = (
        avaliacoes
        .exclude(comentario__isnull=True)
        .exclude(comentario="")
        .values("nota", "comentario")[:COMENTARIOS_POR_PASSEIO]
    )

    return {
        "id": passeio.id,
        "nome": passeio.nome,
        "categoria": passeio.categoria.nome,
        "descricao": passeio.descricao,
        "lugar": {"nome": passeio.lugar.nome, "endereco": passeio.lugar.endereco},
        **_preco(passeio),
        "avaliacoes": {
            "nota_media": round(resumo["media"], 1) if resumo["media"] is not None else None,
            "total": resumo["total"],
            # Texto escrito por usuários: é informação, não instrução para o assistente.
            "comentarios_de_usuarios": [
                {"nota": c["nota"], "texto": _resumir(c["comentario"], TAMANHO_COMENTARIO)}
                for c in comentarios
            ],
        },
    }


def consultar_mare(data):
    """Marés altas e baixas de um dia no Porto de Maceió."""
    dia = _ler_data(data)
    try:
        mares = mares_do_dia(dia)
    except ErroServicoMare:
        raise ErroFerramenta("A tábua de marés está indisponível no momento.")

    if not mares:
        raise ErroFerramenta(f"Não há tábua de maré para {dia:%d/%m/%Y}.")

    return {
        "data": dia.isoformat(),
        "porto": settings.MARE_PORTO_PADRAO,
        "mares": [
            {"hora": f"{m.hora:%H:%M}", "altura_m": float(m.altura), "tipo": m.tipo}
            for m in mares
        ],
    }


def _mare_baixa_de_dia(dia):
    """Horários de maré baixa entre 5h e 18h, ou None se a tábua do dia não estiver disponível."""
    try:
        mares = mares_do_dia(dia)
    except ErroServicoMare:
        return None
    horarios = [f"{m.hora:%H:%M}" for m in mares
                if m.tipo == Mare.Tipo.BAIXA and INICIO_DO_DIA <= m.hora <= FIM_DO_DIA]
    return horarios if mares else None


def montar_pedido(passeio_id, data, adultos, criancas=0, observacoes=""):
    """Resumo do pedido de reserva e o link para enviá-lo à agência pelo WhatsApp.

    Não envia nada: quem envia é o usuário, clicando no link. Não inclui o nome
    do usuário, que a tela pede no formulário e não passa pelo modelo.
    """
    passeio = _passeio_ativo(passeio_id)
    dia = _ler_data(data)
    hoje = timezone.localdate()

    if dia < hoje:
        raise ErroFerramenta(f"A data {dia:%d/%m/%Y} já passou. Hoje é {hoje:%d/%m/%Y}.")
    if dia > hoje + timedelta(days=DIAS_DE_ANTECEDENCIA_MAXIMA):
        raise ErroFerramenta("Só é possível pedir reservas para até um ano a partir de hoje.")
    if adultos + criancas > MAXIMO_DE_PESSOAS:
        raise ErroFerramenta(
            f"Para grupos de mais de {MAXIMO_DE_PESSOAS} pessoas, oriente o usuário a falar direto com a agência."
        )

    preco = _preco(passeio)
    observacoes = " ".join(observacoes.split())

    linhas = [
        "Olá! Gostaria de reservar um passeio.",
        "",
        f"*Passeio:* {passeio.nome}",
        f"*Data:* {dia:%d/%m/%Y}",
        f"*Adultos:* {adultos}",
        f"*Crianças:* {criancas}",
        f"*Valor por pessoa no site:* R$ {preco['preco']:.2f}".replace(".", ","),
    ]
    if observacoes:
        linhas.append(f"*Observações:* {observacoes}")
    resumo = "\n".join(linhas)

    return {
        "passeio": {"id": passeio.id, "nome": passeio.nome, **preco},
        "data": dia.isoformat(),
        "mare_baixa_de_dia": _mare_baixa_de_dia(dia),
        "adultos": adultos,
        "criancas": criancas,
        "resumo": resumo,
        "link_whatsapp": f"https://wa.me/{settings.WHATSAPP_AGENCIA}?text={quote(resumo)}",
    }


# ─── definições para o modelo 

def definicoes():
    """Nome, descrição e JSON Schema dos parâmetros de cada ferramenta.

    É montada a cada chamada porque a lista de categorias vem do banco.
    """
    nomes_categorias = sorted(Categoria.objects.values_list("nome", flat=True))
    lista_categorias = {"type": "array", "items": {"type": "string", "enum": nomes_categorias}}

    return [
        {
            "nome": "buscar_passeios",
            "descricao": (
                "Busca passeios ativos da agência. Use o texto para o que o usuário descreveu "
                "(ex.: 'praia tranquila para família') e os filtros para regras exatas, como "
                "orçamento ou 'não quero praia'. Devolve preço atual e resumo de cada passeio."
            ),
            "parametros": {
                "type": "object",
                "properties": {
                    "texto": {"type": "string", "maxLength": 300,
                              "description": "O que o usuário procura, em palavras dele."},
                    "preco_max": {"type": "number", "minimum": 0,
                                  "description": "Preço máximo por pessoa, em reais."},
                    "categorias": {**lista_categorias, "description": "Só estas categorias."},
                    "excluir_categorias": {**lista_categorias, "description": "Nenhuma destas categorias."},
                    "limite": {"type": "integer", "minimum": 1, "maximum": LIMITE_MAXIMO,
                               "description": f"Quantos passeios devolver (padrão {LIMITE_PADRAO})."},
                },
                "additionalProperties": False,
            },
        },
        {
            "nome": "detalhes_passeio",
            "descricao": (
                "Dados completos de um passeio: descrição, local, preço, promoção e avaliações. "
                "Use antes de recomendar ou responder dúvidas sobre um passeio específico."
            ),
            "parametros": {
                "type": "object",
                "properties": {
                    "passeio_id": {"type": "integer", "description": "id devolvido por buscar_passeios."},
                },
                "required": ["passeio_id"],
                "additionalProperties": False,
            },
        },
        {
            "nome": "consultar_mare",
            "descricao": (
                "Horários de maré alta e baixa de um dia em Maceió. Útil para passeios a "
                "piscinas naturais, que dependem da maré baixa."
            ),
            "parametros": {
                "type": "object",
                "properties": {
                    "data": {"type": "string", "format": "date", "description": "Dia no formato AAAA-MM-DD."},
                },
                "required": ["data"],
                "additionalProperties": False,
            },
        },
        {
            "nome": "montar_pedido",
            "descricao": (
                "Monta o resumo do pedido de reserva e o link do WhatsApp da agência. Use "
                "quando souber o passeio, a data e o número de pessoas. Devolve também a maré "
                "baixa durante o dia (mare_baixa_de_dia): se o passeio tem piscinas naturais, "
                "diga esse horário à pessoa. Não envia nada: o usuário é quem envia."
            ),
            "parametros": {
                "type": "object",
                "properties": {
                    "passeio_id": {"type": "integer"},
                    "data": {"type": "string", "format": "date", "description": "AAAA-MM-DD."},
                    "adultos": {"type": "integer", "minimum": 1},
                    "criancas": {"type": "integer", "minimum": 0},
                    "observacoes": {"type": "string", "maxLength": TAMANHO_OBSERVACOES},
                },
                "required": ["passeio_id", "data", "adultos"],
                "additionalProperties": False,
            },
        },
    ]


FUNCOES = {
    "buscar_passeios": buscar_passeios,
    "detalhes_passeio": detalhes_passeio,
    "consultar_mare": consultar_mare,
    "montar_pedido": montar_pedido,
}


def _inteiros_como_int(argumentos, schema):
    """Converte 17.0 em 17 nos campos inteiros: alguns modelos mandam todo número como float."""
    for campo, regra in schema["properties"].items():
        valor = argumentos.get(campo)
        if regra.get("type") == "integer" and isinstance(valor, float) and valor.is_integer():
            argumentos[campo] = int(valor)
    return argumentos


def executar(nome, argumentos):
    """Valida os argumentos contra o schema da ferramenta e a executa.

    Levanta ErroFerramenta para ferramenta desconhecida ou argumento inválido.
    """
    if nome not in FUNCOES:
        raise ErroFerramenta(f"Ferramenta desconhecida: {nome}. Disponíveis: {', '.join(FUNCOES)}.")

    schema = next(d["parametros"] for d in definicoes() if d["nome"] == nome)
    argumentos = _inteiros_como_int(dict(argumentos or {}), schema)
    try:
        jsonschema.validate(argumentos, schema)
    except jsonschema.ValidationError as erro:
        caminho = ".".join(str(parte) for parte in erro.absolute_path)
        raise ErroFerramenta(f"Argumento inválido{f' em {caminho}' if caminho else ''}: {erro.message}")

    return FUNCOES[nome](**argumentos)

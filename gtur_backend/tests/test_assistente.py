from datetime import date, datetime
from datetime import timezone as dt_timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import httpx
import pytest
from django.core.cache import cache
from google.genai import errors, types

from turismo.models import Categoria, ConversaAssistente, FotoPasseio, Lugar, Passeio
from turismo.services import assistente
from turismo.services.assistente import ConversaEsgotada, responder
from turismo.services.llm import ChamadaFerramenta, ClienteGemini, ErroLLM, LimiteLLM, RespostaLLM

URL = "/api/turismo/assistente/"
HOJE = date(2026, 12, 13)


# ─── cliente falso: mesmos métodos do ClienteGemini, sem rede ─────────────────

class ClienteFalso:
    modelo = "modelo-falso"

    def __init__(self, *respostas):
        self.respostas = list(respostas)
        self.pedidos = []  # (historico, permitir_ferramentas) de cada chamada

    def mensagem_usuario(self, texto):
        return {"papel": "usuario", "texto": texto}

    def resposta_em_texto(self, texto):
        return {"papel": "modelo", "texto": texto}

    def resultados_ferramentas(self, resultados):
        return {"papel": "ferramentas", "resultados": [[c.nome, r] for c, r in resultados]}

    def para_json(self, item):
        return item

    def de_json(self, dados):
        return dados

    def gerar(self, historico, sistema, ferramentas, permitir_ferramentas=True):
        self.pedidos.append((list(historico), permitir_ferramentas, sistema, ferramentas))
        proxima = self.respostas.pop(0)
        if isinstance(proxima, Exception):
            raise proxima
        return proxima


def texto(t, entrada=10, saida=5):
    return RespostaLLM(texto=t, item={"papel": "modelo", "texto": t}, tokens_entrada=entrada, tokens_saida=saida)


def chama(*chamadas):
    lista = [ChamadaFerramenta(nome=n, argumentos=a, id=f"c{i}") for i, (n, a) in enumerate(chamadas)]
    return RespostaLLM(texto="", chamadas=lista, item={"papel": "modelo", "chamadas": [n for n, _ in chamadas]},
                       tokens_entrada=20, tokens_saida=3)


def notas_por_nome(texto, passeios):
    return [{"Praia do Gunga": 0.9, "Maragogi": 0.5}[p.nome] for p in passeios]


@pytest.fixture(autouse=True)
def ambiente():
    cache.clear()
    with patch("turismo.services.assistente.timezone.localdate", return_value=HOJE), \
         patch("turismo.services.ferramentas_assistente.timezone.localdate", return_value=HOJE):
        yield
    cache.clear()


@pytest.fixture
def catalogo(db):
    praias = Categoria.objects.create(nome="Praias")
    lugar = Lugar.objects.create(nome="Maceió", descricao="Capital", endereco="Maceió, AL",
                                 latitude=-9.66, longitude=-35.73, categoria=praias)
    criar = lambda nome, preco: Passeio.objects.create(  # noqa: E731
        nome=nome, descricao=f"Descrição de {nome}.", preco=Decimal(preco), categoria=praias, lugar=lugar)
    return {"gunga": criar("Praia do Gunga", "80.00"), "maragogi": criar("Maragogi", "120.00")}


# ─── loop do agente ───────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestResponder:
    def test_resposta_direta_salva_historico_e_tokens(self):
        conversa = ConversaAssistente()
        cliente = ClienteFalso(texto("Olá! Quantas pessoas vão?"))

        resposta = responder(conversa, "oi", cliente)

        assert resposta.texto == "Olá! Quantas pessoas vão?"
        assert resposta.modo == "assistente"
        conversa.refresh_from_db()
        assert conversa.historico == [
            {"papel": "usuario", "texto": "oi"},
            {"papel": "modelo", "texto": "Olá! Quantas pessoas vão?"},
        ]
        assert (conversa.mensagens_do_usuario, conversa.tokens_entrada, conversa.tokens_saida) == (1, 10, 5)
        assert conversa.modelo == "modelo-falso"

    def test_instrucoes_tem_a_data_de_hoje_e_as_ferramentas_vao_junto(self):
        cliente = ClienteFalso(texto("ok"))
        responder(ConversaAssistente(), "oi", cliente)

        _, _, sistema, ferramentas = cliente.pedidos[0]
        assert "Hoje é 13/12/2026 (domingo)." in sistema
        assert [f["nome"] for f in ferramentas] == ["buscar_passeios", "detalhes_passeio",
                                                     "consultar_mare", "montar_pedido"]

    def test_executa_ferramentas_e_devolve_os_passeios_citados(self, catalogo):
        cliente = ClienteFalso(
            chama(("buscar_passeios", {"preco_max": 100})),
            texto("Recomendo a Praia do Gunga, por R$ 80 por pessoa."),
        )

        resposta = responder(ConversaAssistente(), "praia até 100 reais", cliente)

        historico_segunda_chamada = cliente.pedidos[1][0]
        resultado = historico_segunda_chamada[-1]["resultados"][0]
        assert resultado[0] == "buscar_passeios"
        assert [p["nome"] for p in resultado[1]["passeios"]] == ["Praia do Gunga"]
        assert resposta.passeios == [{"id": catalogo["gunga"].id, "nome": "Praia do Gunga",
                                      "preco": 80.0, "preco_sem_desconto": None}]

    def test_passeio_que_nao_veio_das_ferramentas_nao_vira_card(self, catalogo):
        cliente = ClienteFalso(texto("O Maragogi é ótimo!"))  # nome citado sem consulta
        resposta = responder(ConversaAssistente(), "oi", cliente)
        assert resposta.passeios == []

    def test_cards_seguem_a_ordem_do_texto(self, catalogo):
        cliente = ClienteFalso(
            chama(("buscar_passeios", {})),
            texto("Maragogi tem piscinas naturais; a Praia do Gunga é mais tranquila."),
        )
        resposta = responder(ConversaAssistente(), "praias", cliente)
        assert [p["nome"] for p in resposta.passeios] == ["Maragogi", "Praia do Gunga"]

    def test_erro_de_ferramenta_volta_para_o_modelo(self, catalogo):
        cliente = ClienteFalso(
            chama(("detalhes_passeio", {"passeio_id": 999})),
            texto("Não encontrei esse passeio."),
        )
        responder(ConversaAssistente(), "detalhes do 999", cliente)

        resultado = cliente.pedidos[1][0][-1]["resultados"][0][1]
        assert "Não existe passeio ativo com id 999" in resultado["erro"]

    def test_montar_pedido_vai_na_resposta(self, catalogo):
        cliente = ClienteFalso(
            chama(("montar_pedido", {"passeio_id": catalogo["gunga"].id, "data": "2026-12-20", "adultos": 2})),
            texto("Pronto! Toque no botão para enviar o pedido da Praia do Gunga."),
        )
        resposta = responder(ConversaAssistente(), "pode fechar", cliente)

        assert resposta.pedido["link_whatsapp"].startswith("https://wa.me/")
        assert resposta.passeios[0]["nome"] == "Praia do Gunga"

    def test_tira_links_e_negrito_do_texto(self):
        cliente = ClienteFalso(texto("**Pronto!** Toque no botão. https://wa.me/55829?text=Ol%C3%A1 Até mais."))
        resposta = responder(ConversaAssistente(), "oi", cliente)
        assert resposta.texto == "Pronto! Toque no botão. Até mais."

    def test_card_do_pedido_aparece_mesmo_sem_o_nome_no_texto(self, catalogo):
        cliente = ClienteFalso(
            chama(("buscar_passeios", {})),
            chama(("montar_pedido", {"passeio_id": catalogo["maragogi"].id, "data": "2026-12-20", "adultos": 1})),
            texto("Tudo pronto! Também gostei da Praia do Gunga."),
        )
        resposta = responder(ConversaAssistente(), "fecha", cliente)
        assert [p["nome"] for p in resposta.passeios] == ["Maragogi", "Praia do Gunga"]

    def test_registra_as_ferramentas_usadas(self, catalogo):
        cliente = ClienteFalso(
            chama(("buscar_passeios", {"preco_max": 100}), ("detalhes_passeio", {"passeio_id": 999})),
            texto("ok"),
        )
        resposta = responder(ConversaAssistente(), "praia", cliente)

        assert [(c["nome"], c["argumentos"]) for c in resposta.ferramentas] == [
            ("buscar_passeios", {"preco_max": 100}), ("detalhes_passeio", {"passeio_id": 999})]
        assert "resultado" in resposta.ferramentas[0] and "erro" in resposta.ferramentas[1]
        assert (resposta.tokens_entrada, resposta.tokens_saida) == (30, 8)

    def test_para_depois_do_limite_de_rodadas(self, catalogo):
        insistente = [chama(("buscar_passeios", {})) for _ in range(assistente.MAX_RODADAS)]
        cliente = ClienteFalso(*insistente)
        conversa = ConversaAssistente()

        resposta = responder(conversa, "praias", cliente)

        assert len(cliente.pedidos) == assistente.MAX_RODADAS
        assert [permitir for _, permitir, _, _ in cliente.pedidos] == [True] * (assistente.MAX_RODADAS - 1) + [False]
        assert resposta.texto == assistente.RESPOSTA_VAZIA
        # O histórico termina com uma resposta do modelo, para o próximo turno ser válido.
        assert conversa.historico[-1] == {"papel": "modelo", "texto": assistente.RESPOSTA_VAZIA}

    def test_continua_a_conversa_com_o_historico_salvo(self):
        conversa = ConversaAssistente()
        responder(conversa, "oi", ClienteFalso(texto("Oi! Vão quantas pessoas?")))

        cliente = ClienteFalso(texto("Ótimo, 2 pessoas."))
        responder(ConversaAssistente.objects.get(pk=conversa.pk), "2", cliente)

        assert [item["texto"] for item in cliente.pedidos[0][0]] == ["oi", "Oi! Vão quantas pessoas?", "2"]

    def test_limite_do_modelo_cai_na_busca_simples_sem_salvar(self, catalogo):
        conversa = ConversaAssistente()
        with patch("turismo.services.sugestao_service.pontuar_semelhanca", side_effect=notas_por_nome):
            resposta = responder(conversa, "praia", ClienteFalso(LimiteLLM("cota")))

        assert resposta.modo == "busca_simples"
        assert [p["nome"] for p in resposta.passeios] == ["Praia do Gunga", "Maragogi"]
        assert conversa.pk is None or not ConversaAssistente.objects.filter(pk=conversa.pk).exists()

    def test_outros_erros_do_modelo_sobem_sem_salvar(self):
        conversa = ConversaAssistente()
        with pytest.raises(ErroLLM):
            responder(conversa, "oi", ClienteFalso(ErroLLM("fora do ar")))
        assert not ConversaAssistente.objects.exists()

    def test_conversa_no_limite_de_mensagens(self):
        conversa = ConversaAssistente(mensagens_do_usuario=assistente.MAX_MENSAGENS_POR_CONVERSA)
        with pytest.raises(ConversaEsgotada):
            responder(conversa, "oi", ClienteFalso())


# ─── endpoint ─────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestAssistenteView:
    def usar(self, *respostas):
        return patch("turismo.services.assistente.ClienteGemini", return_value=ClienteFalso(*respostas))

    def test_nova_conversa_e_continuacao(self, api_client):
        with self.usar(texto("Oi! Quantas pessoas?")):
            primeira = api_client.post(URL, {"mensagem": "oi"}, format="json")
        assert primeira.status_code == 200
        conversa_id = primeira.data["conversa_id"]
        assert primeira.data["resposta"] == "Oi! Quantas pessoas?"
        assert primeira.data["passeios"] == [] and primeira.data["pedido"] is None

        with self.usar(texto("Certo.")):
            segunda = api_client.post(URL, {"mensagem": "2", "conversa_id": str(conversa_id)}, format="json")
        assert segunda.data["conversa_id"] == conversa_id
        assert ConversaAssistente.objects.get(pk=conversa_id).mensagens_do_usuario == 2

    @pytest.mark.parametrize("corpo", [{}, {"mensagem": ""}, {"mensagem": "x" * 1001},
                                       {"mensagem": "oi", "conversa_id": "abc"}])
    def test_mensagem_invalida(self, api_client, corpo):
        assert api_client.post(URL, corpo, format="json").status_code == 400

    def test_conversa_inexistente(self, api_client):
        res = api_client.post(URL, {"mensagem": "oi", "conversa_id": "00000000-0000-0000-0000-000000000000"},
                              format="json")
        assert res.status_code == 404

    def test_conversa_esgotada(self, api_client):
        conversa = ConversaAssistente.objects.create(mensagens_do_usuario=assistente.MAX_MENSAGENS_POR_CONVERSA)
        res = api_client.post(URL, {"mensagem": "oi", "conversa_id": str(conversa.pk)}, format="json")
        assert res.status_code == 400

    def test_sem_chave_do_gemini_responde_503(self, api_client, settings):
        settings.GEMINI_API_KEY = ""
        assert api_client.post(URL, {"mensagem": "oi"}, format="json").status_code == 503

    def test_busca_simples_nao_cria_conversa(self, api_client, catalogo):
        with self.usar(LimiteLLM("cota")), \
             patch("turismo.services.sugestao_service.pontuar_semelhanca", side_effect=notas_por_nome):
            res = api_client.post(URL, {"mensagem": "praia"}, format="json")
        assert res.data["modo"] == "busca_simples"
        assert res.data["conversa_id"] is None
        assert not ConversaAssistente.objects.exists()

    def test_cards_levam_a_foto_mais_recente(self, api_client, catalogo):
        antiga = FotoPasseio.objects.create(passeio=catalogo["gunga"], imagem="passeios/antiga.jpg")
        FotoPasseio.objects.filter(pk=antiga.pk).update(criado_em=datetime(2026, 1, 1, tzinfo=dt_timezone.utc))
        FotoPasseio.objects.create(passeio=catalogo["gunga"], imagem="passeios/nova.jpg")
        with self.usar(LimiteLLM("cota")), \
             patch("turismo.services.sugestao_service.pontuar_semelhanca", side_effect=notas_por_nome):
            res = api_client.post(URL, {"mensagem": "praia"}, format="json")
        fotos = {c["nome"]: c["foto"] for c in res.data["passeios"]}
        assert fotos["Praia do Gunga"].startswith("http://testserver/")
        assert fotos["Praia do Gunga"].endswith("passeios/nova.jpg")
        assert fotos["Maragogi"] is None

    def test_limite_por_ip(self, api_client, settings):
        settings.ASSISTENTE_LIMITE_POR_IP = "2/hour"
        with self.usar(texto("a"), texto("b")):
            for _ in range(2):
                assert api_client.post(URL, {"mensagem": "oi"}, format="json").status_code == 200
        assert api_client.post(URL, {"mensagem": "oi"}, format="json").status_code == 429


# ─── ClienteGemini, com o SDK simulado ────────────────────────────────────────

def resposta_gemini(partes, entrada=100, saida=20, pensamento=7):
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=partes))],
        usage_metadata=types.GenerateContentResponseUsageMetadata(
            prompt_token_count=entrada, candidates_token_count=saida, thoughts_token_count=pensamento),
    )


@pytest.fixture
def sdk():
    return MagicMock()


@pytest.fixture
def gemini(sdk):
    return ClienteGemini(modelo="gemini-teste", cliente=sdk)


FERRAMENTAS = [{"nome": "buscar_passeios", "descricao": "Busca", "parametros": {"type": "object", "properties": {}}}]


class TestClienteGemini:
    def test_monta_o_pedido_com_ferramentas_e_sem_chamada_automatica(self, gemini, sdk):
        sdk.models.generate_content.return_value = resposta_gemini([types.Part.from_text(text="oi")])
        historico = [gemini.mensagem_usuario("olá")]

        gemini.gerar(historico, "instruções", FERRAMENTAS)

        kwargs = sdk.models.generate_content.call_args.kwargs
        config = kwargs["config"]
        assert kwargs["model"] == "gemini-teste" and kwargs["contents"] == historico
        assert config.system_instruction == "instruções"
        assert config.automatic_function_calling.disable is True
        declaracao = config.tools[0].function_declarations[0]
        assert (declaracao.name, declaracao.parameters_json_schema) == ("buscar_passeios", FERRAMENTAS[0]["parametros"])
        assert config.tool_config.function_calling_config.mode == types.FunctionCallingConfigMode.AUTO

    def test_proibir_ferramentas(self, gemini, sdk):
        sdk.models.generate_content.return_value = resposta_gemini([types.Part.from_text(text="oi")])
        gemini.gerar([], "s", FERRAMENTAS, permitir_ferramentas=False)
        config = sdk.models.generate_content.call_args.kwargs["config"]
        assert config.tool_config.function_calling_config.mode == types.FunctionCallingConfigMode.NONE

    def test_le_texto_chamadas_e_tokens_ignorando_pensamentos(self, gemini, sdk):
        sdk.models.generate_content.return_value = resposta_gemini([
            types.Part(text="pensando...", thought=True),
            types.Part.from_text(text="Vou buscar."),
            types.Part(function_call=types.FunctionCall(name="buscar_passeios", args={"preco_max": 100.0}, id="x1"),
                       thought_signature=b"assinatura"),
        ])

        resposta = gemini.gerar([], "s", FERRAMENTAS)

        assert resposta.texto == "Vou buscar."
        assert resposta.chamadas == [ChamadaFerramenta(nome="buscar_passeios", argumentos={"preco_max": 100.0}, id="x1")]
        assert (resposta.tokens_entrada, resposta.tokens_saida) == (100, 27)

    def test_historico_ida_e_volta_preserva_a_assinatura(self, gemini, sdk):
        sdk.models.generate_content.return_value = resposta_gemini([
            types.Part(function_call=types.FunctionCall(name="buscar_passeios", args={}), thought_signature=b"\x00\xff"),
        ])
        item = gemini.gerar([], "s", FERRAMENTAS).item

        assert gemini.de_json(gemini.para_json(item)) == item
        assert gemini.de_json(gemini.para_json(item)).parts[0].thought_signature == b"\x00\xff"

    def test_resultados_de_ferramentas(self, gemini):
        chamada = ChamadaFerramenta(nome="consultar_mare", argumentos={}, id="c9")
        item = gemini.resultados_ferramentas([(chamada, {"erro": "sem dados"})])
        resposta = item.parts[0].function_response
        assert (item.role, resposta.name, resposta.id, resposta.response) == ("user", "consultar_mare", "c9",
                                                                              {"erro": "sem dados"})

    @pytest.mark.parametrize("falha, esperado", [
        (errors.ClientError(429, {"error": {"code": 429, "message": "esgotado", "status": "RESOURCE_EXHAUSTED"}}), LimiteLLM),
        (errors.ServerError(500, {"error": {"code": 500, "message": "erro", "status": "INTERNAL"}}), ErroLLM),
        (httpx.ConnectTimeout("demorou"), ErroLLM),
    ])
    def test_erros_do_sdk(self, gemini, sdk, falha, esperado):
        sdk.models.generate_content.side_effect = falha
        with pytest.raises(esperado):
            gemini.gerar([], "s", FERRAMENTAS)

    def test_resposta_vazia_ou_bloqueada(self, gemini, sdk):
        sdk.models.generate_content.return_value = types.GenerateContentResponse(candidates=[])
        with pytest.raises(ErroLLM, match="não devolveu resposta"):
            gemini.gerar([], "s", FERRAMENTAS)

    def test_sem_chave(self, settings):
        settings.GEMINI_API_KEY = ""
        with pytest.raises(ErroLLM, match="GEMINI_API_KEY"):
            ClienteGemini()

    def test_com_chave_cria_o_cliente_do_sdk(self, settings):
        settings.GEMINI_API_KEY = "chave-de-teste"
        with patch("turismo.services.llm.genai.Client") as client:
            ClienteGemini()
        assert client.call_args.kwargs["api_key"] == "chave-de-teste"
        assert 429 not in client.call_args.kwargs["http_options"].retry_options.http_status_codes

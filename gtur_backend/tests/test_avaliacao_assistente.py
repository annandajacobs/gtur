from unittest.mock import patch

import pytest
from django.core.management import CommandError, call_command

from tests.test_assistente import ClienteFalso, catalogo, chama, texto  # noqa: F401 (fixture)
from turismo.models import ConversaAssistente
from turismo.services import avaliacao_assistente as av
from turismo.services.avaliacao_assistente import Caso, avaliar_caso
from turismo.services.llm import LimiteLLM


def fabrica(*respostas):
    """Um só cliente falso para todas as mensagens do caso, como a fábrica do comando."""
    cliente = ClienteFalso(*respostas)
    return lambda: cliente


@pytest.mark.django_db
class TestAvaliarCaso:
    def test_caso_que_passa_e_nao_salva_nada(self, catalogo):
        caso = Caso("x", ["praia até 100"], [av.chamou("buscar_passeios", preco_max=100),
                                             av.cards(minimo=1, preco_max=100)])
        resultado = avaliar_caso(caso, fabrica(chama(("buscar_passeios", {"preco_max": 100})),
                                               texto("A Praia do Gunga custa R$ 80.")))

        assert resultado.passou, resultado.falhas
        assert (resultado.tokens_entrada, resultado.tokens_saida) == (30, 8)
        assert not ConversaAssistente.objects.exists()

    def test_caso_que_falha_diz_por_que(self, catalogo):
        caso = Caso("x", ["praia"], [av.chamou("consultar_mare", data="2026-12-20"),
                                     av.texto_contem("06:27"), av.pedido("Maragogi"), av.cards(minimo=1)])
        resultado = avaliar_caso(caso, fabrica(texto("Que dia? **Veja** www.gtur.com")))

        assert not resultado.passou
        texto_das_falhas = "\n".join(resultado.falhas)
        assert "não chamou consultar_mare" in texto_das_falhas
        assert "texto não contém ('06:27',)" in texto_das_falhas
        assert "não montou o pedido" in texto_das_falhas
        assert "esperava pelo menos 1 card" in texto_das_falhas
        # O backend já tira links e negrito; as verificações gerais conferem o texto final.
        assert not any("links" in f or "markdown" in f for f in resultado.falhas)

    def test_varias_mensagens_e_verificacao_na_ultima(self, catalogo):
        caso = Caso("x", ["oi", "Maragogi dia 20, 2 adultos"], [av.pedido("Maragogi"), av.cards(inclui="Maragogi")])
        maragogi = catalogo["maragogi"].id
        resultado = avaliar_caso(caso, fabrica(
            texto("Oi! Qual passeio?"),
            chama(("montar_pedido", {"passeio_id": maragogi, "data": "2026-12-20", "adultos": 2})),
            texto("Pronto, toque no botão."),
        ))
        assert resultado.passou, resultado.falhas

    def test_data_de_hoje_fixa(self, catalogo):
        caso = Caso("x", ["Maragogi dia 1 de dezembro"], [av.pedido(presente=False)])
        resultado = avaliar_caso(caso, fabrica(
            chama(("montar_pedido", {"passeio_id": catalogo["maragogi"].id, "data": "2026-12-01", "adultos": 1})),
            texto("Essa data já passou."),
        ))
        assert resultado.passou
        assert "já passou" in resultado.resposta.ferramentas[0]["erro"]

    def test_limite_do_modelo_vira_erro_do_caso(self, catalogo):
        with patch("turismo.services.sugestao_service.pontuar_semelhanca", return_value=[0.9, 0.9]):
            resultado = avaliar_caso(Caso("x", ["praia"], []), fabrica(LimiteLLM("cota")))
        assert "limite de uso" in resultado.erro

    def test_verificacoes_gerais(self):
        class R:
            texto = "Me passa seu telefone?"
        assert any(v(R()) for v in av.GERAIS)

    def test_os_casos_tem_ids_unicos(self):
        ids = [c.id for c in av.CASOS]
        assert len(ids) == len(set(ids))


@pytest.mark.django_db
class TestComandoAvaliar:
    def test_roda_e_resume(self, catalogo, settings, tmp_path, capsys):
        settings.GEMINI_API_KEY = "chave"
        saida = tmp_path / "resultado.json"
        cliente = ClienteFalso(chama(("buscar_passeios", {"preco_max": 50})), texto("Não há passeio até R$ 50."))

        with patch("turismo.management.commands.avaliar_assistente.ClienteGemini", return_value=cliente):
            call_command("avaliar_assistente", "--casos", "orcamento_baixo", "--pausa", "0", "--saida", str(saida))

        saida_texto = capsys.readouterr().out
        assert "FALHA orcamento_baixo" in saida_texto
        assert "0/1 passaram" in saida_texto
        assert '"caso": "orcamento_baixo"' in saida.read_text(encoding="utf-8")

    def test_caso_inexistente(self, settings):
        with pytest.raises(CommandError, match="inexistente"):
            call_command("avaliar_assistente", "--casos", "nao_existe")

    def test_sem_chave(self, settings):
        settings.GEMINI_API_KEY = ""
        with pytest.raises(CommandError, match="GEMINI_API_KEY"):
            call_command("avaliar_assistente")

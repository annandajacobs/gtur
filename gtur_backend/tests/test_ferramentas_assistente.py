from datetime import date, time, timedelta
from decimal import Decimal
from unittest.mock import patch
from urllib.parse import unquote

import pytest
from django.utils import timezone

from core.models import Usuario
from interacoes.models import AvaliacaoPasseio
from turismo.models import Categoria, Lugar, Mare, Passeio, Promocao, PromocaoPasseio
from turismo.services import ferramentas_assistente as f
from turismo.services.ferramentas_assistente import ErroFerramenta, executar

HOJE = date(2026, 12, 13)
PONTUAR = "turismo.services.sugestao_service.pontuar_semelhanca"
MARES_DO_DIA = "turismo.services.ferramentas_assistente.mares_do_dia"


@pytest.fixture(autouse=True)
def hoje_fixo():
    with patch("turismo.services.ferramentas_assistente.timezone.localdate", return_value=HOJE):
        yield


@pytest.fixture
def catalogo(db):
    praias = Categoria.objects.create(nome="Praias")
    cultura = Categoria.objects.create(nome="Passeios Culturais")
    lugar = Lugar.objects.create(nome="Maceió", descricao="Capital", endereco="Maceió, AL",
                                 latitude=-9.66, longitude=-35.73, categoria=praias)

    def passeio(nome, preco, categoria, ativo=True):
        return Passeio.objects.create(nome=nome, descricao=f"Descrição de {nome}.", preco=Decimal(preco),
                                      categoria=categoria, lugar=lugar, ativo=ativo)

    return {
        "gunga": passeio("Praia do Gunga", "80.00", praias),
        "maragogi": passeio("Maragogi", "120.00", praias),
        "city_tour": passeio("City Tour em Maceió", "50.00", cultura),
        "inativo": passeio("Passeio antigo", "10.00", praias, ativo=False),
    }


def ids(resultado):
    return [p["id"] for p in resultado["passeios"]]


def com_promocao(passeio, porcentagem):
    agora = timezone.now()
    promocao = Promocao.objects.create(nome="Verão", tipo="passeio",
                                       data_inicio=agora - timedelta(days=1), data_fim=agora + timedelta(days=5))
    PromocaoPasseio.objects.create(passeio=passeio, promocao=promocao,
                                   valor_desconto=Decimal(porcentagem), tipo_desconto="porcentagem")


# ─── buscar_passeios ──────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestBuscarPasseios:
    def test_sem_filtros_traz_os_ativos_do_mais_barato_ao_mais_caro(self, catalogo):
        resultado = executar("buscar_passeios", {})
        assert ids(resultado) == [catalogo[k].id for k in ("city_tour", "gunga", "maragogi")]

    def test_excluir_categoria_resolve_nao_quero_praia(self, catalogo):
        resultado = executar("buscar_passeios", {"excluir_categorias": ["Praias"]})
        assert ids(resultado) == [catalogo["city_tour"].id]

    def test_filtra_por_categoria_sem_diferenciar_maiusculas(self, catalogo):
        resultado = f.buscar_passeios(categorias=["praias"])
        assert set(ids(resultado)) == {catalogo["gunga"].id, catalogo["maragogi"].id}

    def test_categoria_inexistente_lista_as_validas(self, catalogo):
        with pytest.raises(ErroFerramenta, match="Passeios Culturais, Praias"):
            f.buscar_passeios(categorias=["Neve"])

    def test_preco_max_usa_o_preco_com_promocao(self, catalogo):
        com_promocao(catalogo["maragogi"], "50")  # 120 vira 60

        resultado = executar("buscar_passeios", {"preco_max": 70})

        assert set(ids(resultado)) == {catalogo["city_tour"].id, catalogo["maragogi"].id}
        maragogi = next(p for p in resultado["passeios"] if p["id"] == catalogo["maragogi"].id)
        assert maragogi["preco"] == 60.0
        assert maragogi["preco_sem_desconto"] == 120.0
        assert maragogi["promocao"]["nome"] == "Verão"

    def test_texto_ordena_por_semelhanca_e_corta_os_pouco_parecidos(self, catalogo):
        notas = {"City Tour em Maceió": 0.2, "Praia do Gunga": 0.5, "Maragogi": 0.7}
        with patch(PONTUAR, side_effect=lambda texto, passeios: [notas[p.nome] for p in passeios]) as pontuar:
            resultado = executar("buscar_passeios", {"texto": "piscinas naturais"})

        assert pontuar.call_args.args[0] == "piscinas naturais"
        assert ids(resultado) == [catalogo["maragogi"].id, catalogo["gunga"].id]

    def test_texto_sem_semelhanca_nao_descarta_o_que_atende_aos_filtros(self, catalogo):
        with patch(PONTUAR, side_effect=lambda texto, passeios: [0.1] * len(passeios)):
            resultado = executar("buscar_passeios", {"texto": "barato", "preco_max": 50})

        assert ids(resultado) == [catalogo["city_tour"].id]
        assert "atendem aos filtros" in resultado["mensagem"]

    def test_texto_sem_semelhanca_e_sem_filtros_nao_traz_nada(self, catalogo):
        with patch(PONTUAR, side_effect=lambda texto, passeios: [0.1] * len(passeios)):
            resultado = executar("buscar_passeios", {"texto": "esquiar na neve"})

        assert resultado["passeios"] == []
        assert "Nenhum passeio" in resultado["mensagem"]

    def test_nada_encontrado_avisa(self, catalogo):
        resultado = executar("buscar_passeios", {"preco_max": 1})
        assert resultado["passeios"] == []
        assert "Nenhum passeio" in resultado["mensagem"]

    def test_limite(self, catalogo):
        assert len(executar("buscar_passeios", {"limite": 1})["passeios"]) == 1

    def test_resumo_e_curto(self, catalogo):
        catalogo["gunga"].descricao = "palavra " * 200
        catalogo["gunga"].save()
        resultado = f.buscar_passeios(categorias=["Praias"])
        assert all(len(p["resumo"]) <= f.TAMANHO_RESUMO for p in resultado["passeios"])


# ─── detalhes_passeio ─────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestDetalhesPasseio:
    def test_traz_avaliacoes_sem_nome_dos_usuarios(self, catalogo):
        gunga = catalogo["gunga"]
        for i, (nota, comentario) in enumerate([(5, "Lindo!"), (4, ""), (3, None)]):
            usuario = Usuario.objects.create_user(email=f"u{i}@t.com", password="Senha@1234", first_name=f"Nome{i}")
            AvaliacaoPasseio.objects.create(usuario=usuario, passeio=gunga, nota=nota, comentario=comentario)

        resultado = executar("detalhes_passeio", {"passeio_id": gunga.id})

        assert resultado["nome"] == "Praia do Gunga"
        assert resultado["preco"] == 80.0
        assert resultado["avaliacoes"]["nota_media"] == 4.0
        assert resultado["avaliacoes"]["total"] == 3
        assert resultado["avaliacoes"]["comentarios_de_usuarios"] == [{"nota": 5, "texto": "Lindo!"}]
        assert "Nome0" not in str(resultado)

    def test_sem_avaliacoes(self, catalogo):
        resultado = f.detalhes_passeio(catalogo["city_tour"].id)
        assert resultado["avaliacoes"] == {"nota_media": None, "total": 0, "comentarios_de_usuarios": []}

    @pytest.mark.parametrize("qual", ["inativo", "inexistente"])
    def test_passeio_inativo_ou_inexistente(self, catalogo, qual):
        passeio_id = catalogo["inativo"].id if qual == "inativo" else 99999
        with pytest.raises(ErroFerramenta, match="Não existe passeio ativo"):
            f.detalhes_passeio(passeio_id)


# ─── consultar_mare ───────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestConsultarMare:
    def test_devolve_as_mares_do_dia(self):
        Mare.objects.create(porto="al01", data=HOJE, hora=time(12, 2), altura=Decimal("0.51"), tipo="baixa")

        resultado = executar("consultar_mare", {"data": "2026-12-13"})

        assert resultado["mares"] == [{"hora": "12:02", "altura_m": 0.51, "tipo": "baixa"}]

    def test_data_invalida(self):
        with pytest.raises(ErroFerramenta, match="AAAA-MM-DD"):
            f.consultar_mare("13/12/2026")

    def test_dia_sem_tabua(self):
        with patch(MARES_DO_DIA, return_value=[]), pytest.raises(ErroFerramenta, match="Não há tábua"):
            f.consultar_mare("2027-03-01")

    def test_servico_fora_do_ar(self):
        from turismo.services.mare_service import ErroServicoMare
        with patch(MARES_DO_DIA, side_effect=ErroServicoMare), pytest.raises(ErroFerramenta, match="indisponível"):
            f.consultar_mare("2026-12-13")


# ─── montar_pedido ────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestMontarPedido:
    def test_monta_resumo_e_link(self, catalogo, settings):
        settings.WHATSAPP_AGENCIA = "5582000000000"

        resultado = executar("montar_pedido", {
            "passeio_id": catalogo["gunga"].id, "data": "2026-12-20",
            "adultos": 2, "criancas": 1, "observacoes": "  criança de   4 anos ",
        })

        assert resultado["resumo"] == (
            "Olá! Gostaria de reservar um passeio.\n\n"
            "*Passeio:* Praia do Gunga\n"
            "*Data:* 20/12/2026\n"
            "*Adultos:* 2\n"
            "*Crianças:* 1\n"
            "*Valor por pessoa no site:* R$ 80,00\n"
            "*Observações:* criança de 4 anos"
        )
        assert resultado["link_whatsapp"].startswith("https://wa.me/5582000000000?text=")
        assert unquote(resultado["link_whatsapp"].split("text=")[1]) == resultado["resumo"]

    def test_traz_a_mare_baixa_de_dia(self, catalogo):
        mares = [Mare(porto="al01", data=date(2026, 12, 20), hora=time(h, m), altura=Decimal("0.4"), tipo=tipo)
                 for h, m, tipo in [(0, 10, "baixa"), (6, 27, "baixa"), (12, 34, "alta"), (18, 53, "baixa")]]
        with patch(MARES_DO_DIA, return_value=mares):
            resultado = f.montar_pedido(catalogo["gunga"].id, "2026-12-20", adultos=1)
        assert resultado["mare_baixa_de_dia"] == ["06:27"]

    def test_pedido_sai_mesmo_sem_a_tabua_de_mare(self, catalogo):
        from turismo.services.mare_service import ErroServicoMare
        for falha in ({"return_value": []}, {"side_effect": ErroServicoMare}):
            with patch(MARES_DO_DIA, **falha):
                assert f.montar_pedido(catalogo["gunga"].id, "2026-12-20", adultos=1)["mare_baixa_de_dia"] is None

    def test_aceita_numeros_inteiros_vindos_como_float(self, catalogo):
        resultado = executar("montar_pedido", {
            "passeio_id": float(catalogo["gunga"].id), "data": "2026-12-20", "adultos": 2.0,
        })
        assert "*Adultos:* 2\n" in resultado["resumo"]
        assert "Observações" not in resultado["resumo"]

    @pytest.mark.parametrize("data, mensagem", [
        ("2026-12-12", "já passou"),
        ((HOJE + timedelta(days=400)).isoformat(), "até um ano"),
    ])
    def test_recusa_datas_fora_do_periodo(self, catalogo, data, mensagem):
        with pytest.raises(ErroFerramenta, match=mensagem):
            f.montar_pedido(catalogo["gunga"].id, data, adultos=1)

    def test_grupo_grande_vai_direto_para_a_agencia(self, catalogo):
        with pytest.raises(ErroFerramenta, match="falar direto com a agência"):
            f.montar_pedido(catalogo["gunga"].id, "2026-12-20", adultos=40, criancas=11)

    def test_passeio_inativo(self, catalogo):
        with pytest.raises(ErroFerramenta, match="Não existe passeio ativo"):
            f.montar_pedido(catalogo["inativo"].id, "2026-12-20", adultos=1)


# ─── executar e definicoes ────────────────────────────────────────────────────

@pytest.mark.django_db
class TestExecutar:
    def test_ferramenta_desconhecida(self):
        with pytest.raises(ErroFerramenta, match="Ferramenta desconhecida"):
            executar("apagar_banco", {})

    @pytest.mark.parametrize("nome, argumentos, trecho", [
        ("montar_pedido", {"passeio_id": 1, "data": "2026-12-20"}, "'adultos' is a required property"),
        ("montar_pedido", {"passeio_id": 1, "data": "2026-12-20", "adultos": 0}, "em adultos"),
        ("buscar_passeios", {"categorias": ["Neve"]}, "em categorias.0"),
        ("buscar_passeios", {"sql": "drop table"}, "Additional properties"),
        ("detalhes_passeio", {"passeio_id": "17"}, "em passeio_id"),
    ])
    def test_argumentos_invalidos(self, catalogo, nome, argumentos, trecho):
        with pytest.raises(ErroFerramenta, match="Argumento inválido") as erro:
            executar(nome, argumentos)
        assert trecho in str(erro.value)

    def test_definicoes_cobrem_todas_as_funcoes_e_listam_as_categorias(self, catalogo):
        definicoes = f.definicoes()
        assert [d["nome"] for d in definicoes] == list(f.FUNCOES)
        busca = definicoes[0]["parametros"]["properties"]
        assert busca["categorias"]["items"]["enum"] == ["Passeios Culturais", "Praias"]

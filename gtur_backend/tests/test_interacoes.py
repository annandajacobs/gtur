import pytest
from faker import Faker

from interacoes.models import FavoritoLugar, FavoritoPasseio, AvaliacaoLugar, AvaliacaoPasseio

fake = Faker("pt_BR")


# ─── FAVORITO LUGAR ───────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestFavoritoLugarModel:
    def test_criar_favorito_lugar(self, usuario, lugar):
        fav = FavoritoLugar.objects.create(usuario=usuario, lugar=lugar)
        assert fav.id is not None
        assert fav.usuario == usuario
        assert fav.lugar == lugar

    def test_str_retorna_texto(self, usuario, lugar):
        fav = FavoritoLugar.objects.create(usuario=usuario, lugar=lugar)
        assert str(fav) != ""

    def test_favorito_lugar_unico_por_usuario(self, usuario, lugar):
        FavoritoLugar.objects.create(usuario=usuario, lugar=lugar)
        with pytest.raises(Exception):
            FavoritoLugar.objects.create(usuario=usuario, lugar=lugar)

    def test_criado_em_preenchido(self, usuario, lugar):
        fav = FavoritoLugar.objects.create(usuario=usuario, lugar=lugar)
        assert fav.criado_em is not None


@pytest.mark.django_db
class TestFavoritoLugarView:
    listar_url = "/api/interacoes/favoritos/lugares/"

    def test_listar_favoritos_autenticado(self, auth_client):
        res = auth_client.get(self.listar_url)
        assert res.status_code in [200, 404]

    def test_listar_favoritos_nao_autenticado(self, api_client):
        res = api_client.get(self.listar_url)
        assert res.status_code == 401

    def test_favoritar_lugar(self, auth_client, lugar):
        res = auth_client.post(f"/api/interacoes/favoritos/lugares/{lugar.id}/adicionar/")
        assert res.status_code in [200, 201]

    def test_favoritar_lugar_duas_vezes(self, auth_client, lugar):
        auth_client.post(f"/api/interacoes/favoritos/lugares/{lugar.id}/adicionar/")
        res = auth_client.post(f"/api/interacoes/favoritos/lugares/{lugar.id}/adicionar/")
        assert res.status_code in [200, 201, 400]

    def test_desfavoritar_lugar(self, auth_client, usuario, lugar):
        FavoritoLugar.objects.create(usuario=usuario, lugar=lugar)
        res = auth_client.delete(f"/api/interacoes/favoritos/lugares/{lugar.id}/remover/")
        assert res.status_code in [200, 204]

    def test_favoritar_nao_autenticado(self, api_client, lugar):
        res = api_client.post(f"/api/interacoes/favoritos/lugares/{lugar.id}/adicionar/")
        assert res.status_code == 401


# ─── FAVORITO PASSEIO ─────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestFavoritoPasseioModel:
    def test_criar_favorito_passeio(self, usuario, passeio):
        fav = FavoritoPasseio.objects.create(usuario=usuario, passeio=passeio)
        assert fav.id is not None

    def test_str_retorna_texto(self, usuario, passeio):
        fav = FavoritoPasseio.objects.create(usuario=usuario, passeio=passeio)
        assert str(fav) != ""

    def test_favorito_passeio_unico_por_usuario(self, usuario, passeio):
        FavoritoPasseio.objects.create(usuario=usuario, passeio=passeio)
        with pytest.raises(Exception):
            FavoritoPasseio.objects.create(usuario=usuario, passeio=passeio)


@pytest.mark.django_db
class TestFavoritoPasseioView:
    listar_url = "/api/interacoes/favoritos/passeios/"

    def test_listar_favoritos_autenticado(self, auth_client):
        res = auth_client.get(self.listar_url)
        assert res.status_code in [200, 404]

    def test_listar_favoritos_nao_autenticado(self, api_client):
        res = api_client.get(self.listar_url)
        assert res.status_code == 401

    def test_favoritar_passeio(self, auth_client, passeio):
        res = auth_client.post(f"/api/interacoes/favoritos/passeios/{passeio.id}/adicionar/")
        assert res.status_code in [200, 201]

    def test_desfavoritar_passeio(self, auth_client, usuario, passeio):
        FavoritoPasseio.objects.create(usuario=usuario, passeio=passeio)
        res = auth_client.delete(f"/api/interacoes/favoritos/passeios/{passeio.id}/remover/")
        assert res.status_code in [200, 204]

    def test_favoritar_nao_autenticado(self, api_client, passeio):
        res = api_client.post(f"/api/interacoes/favoritos/passeios/{passeio.id}/adicionar/")
        assert res.status_code == 401


# ─── AVALIAÇÃO LUGAR ──────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestAvaliacaoLugarModel:
    def test_criar_avaliacao_lugar(self, usuario, lugar):
        av = AvaliacaoLugar.objects.create(
            usuario=usuario,
            lugar=lugar,
            nota=5,
            comentario="Incrível!",
            seguranca=5,
            acessibilidade=4,
            limpeza=5,
            custo_beneficio=4,
        )
        assert av.id is not None
        assert av.nota == 5

    def test_str_retorna_texto(self, usuario, lugar):
        av = AvaliacaoLugar.objects.create(
            usuario=usuario, lugar=lugar,
            nota=4, seguranca=4, acessibilidade=4, limpeza=4, custo_beneficio=4,
        )
        assert str(av) != ""

    def test_avaliacao_lugar_unica_por_usuario(self, usuario, lugar):
        AvaliacaoLugar.objects.create(
            usuario=usuario, lugar=lugar,
            nota=4, seguranca=4, acessibilidade=4, limpeza=4, custo_beneficio=4,
        )
        with pytest.raises(Exception):
            AvaliacaoLugar.objects.create(
                usuario=usuario, lugar=lugar,
                nota=3, seguranca=3, acessibilidade=3, limpeza=3, custo_beneficio=3,
            )


@pytest.mark.django_db
class TestAvaliacaoLugarView:
    def test_listar_avaliacoes(self, api_client, lugar):
        res = api_client.get(f"/api/interacoes/avaliacoes/lugares/{lugar.id}/")
        assert res.status_code in [200, 404]

    def test_criar_avaliacao_autenticado(self, auth_client, lugar):
        res = auth_client.post("/api/interacoes/avaliacoes/lugares/criar/", {
            "lugar": lugar.id,
            "nota": 5,
            "comentario": "Ótimo lugar!",
            "seguranca": 5,
            "acessibilidade": 4,
            "limpeza": 5,
            "custo_beneficio": 4,
        }, format="json")
        assert res.status_code in [200, 201]

    def test_criar_avaliacao_nao_autenticado(self, api_client, lugar):
        res = api_client.post("/api/interacoes/avaliacoes/lugares/criar/", {
            "lugar": lugar.id,
            "nota": 5,
            "seguranca": 5,
            "acessibilidade": 4,
            "limpeza": 5,
            "custo_beneficio": 4,
        }, format="json")
        assert res.status_code == 401

    def test_listar_minhas_avaliacoes_autenticado(self, auth_client):
        res = auth_client.get("/api/interacoes/avaliacoes/lugares/minhas/")
        assert res.status_code in [200, 404]

    def test_listar_minhas_avaliacoes_nao_autenticado(self, api_client):
        res = api_client.get("/api/interacoes/avaliacoes/lugares/minhas/")
        assert res.status_code == 401


# ─── AVALIAÇÃO PASSEIO ────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestAvaliacaoPasseioModel:
    def test_criar_avaliacao_passeio(self, usuario, passeio):
        av = AvaliacaoPasseio.objects.create(
            usuario=usuario,
            passeio=passeio,
            nota=4,
            comentario="Muito bom!",
        )
        assert av.id is not None
        assert av.nota == 4

    def test_str_retorna_texto(self, usuario, passeio):
        av = AvaliacaoPasseio.objects.create(usuario=usuario, passeio=passeio, nota=5)
        assert str(av) != ""

    def test_avaliacao_passeio_unica_por_usuario(self, usuario, passeio):
        AvaliacaoPasseio.objects.create(usuario=usuario, passeio=passeio, nota=5)
        with pytest.raises(Exception):
            AvaliacaoPasseio.objects.create(usuario=usuario, passeio=passeio, nota=3)


@pytest.mark.django_db
class TestAvaliacaoPasseioView:
    def test_listar_avaliacoes(self, api_client, passeio):
        res = api_client.get(f"/api/interacoes/avaliacoes/passeios/{passeio.id}/")
        assert res.status_code in [200, 404]

    def test_criar_avaliacao_autenticado(self, auth_client, passeio):
        res = auth_client.post("/api/interacoes/avaliacoes/passeios/criar/", {
            "passeio": passeio.id,
            "nota": 5,
            "comentario": "Excelente passeio!",
        }, format="json")
        assert res.status_code in [200, 201]

    def test_criar_avaliacao_nao_autenticado(self, api_client, passeio):
        res = api_client.post("/api/interacoes/avaliacoes/passeios/criar/", {
            "passeio": passeio.id,
            "nota": 4,
        }, format="json")
        assert res.status_code == 401

    def test_listar_minhas_avaliacoes_autenticado(self, auth_client):
        res = auth_client.get("/api/interacoes/avaliacoes/passeios/minhas/")
        assert res.status_code in [200, 404]

    def test_listar_minhas_avaliacoes_nao_autenticado(self, api_client):
        res = api_client.get("/api/interacoes/avaliacoes/passeios/minhas/")
        assert res.status_code == 401

# ─── AVALIAÇÕES EM DESTAQUE ───────────────────────────────────────────────────

DESTAQUES = "/api/interacoes/avaliacoes/passeios/destaques/"


@pytest.mark.django_db
class TestAvaliacoesDestaque:
    @pytest.fixture
    def avaliar(self, passeio):
        from datetime import datetime, timezone as tz
        from core.models import Usuario

        contador = {"n": 0}

        def criar(nota, comentario="Passeio maravilhoso!", alvo=None, nome="Maria", sobrenome="Souza", dia=1):
            contador["n"] += 1
            usuario = Usuario.objects.create_user(
                email=f"u{contador['n']}@test.com", password="Senha@1234",
                first_name=nome, last_name=sobrenome)
            av = AvaliacaoPasseio.objects.create(
                usuario=usuario, passeio=alvo or passeio, nota=nota, comentario=comentario)
            AvaliacaoPasseio.objects.filter(pk=av.pk).update(criado_em=datetime(2026, 12, dia, tzinfo=tz.utc))
            return av

        return criar

    def test_so_notas_altas_com_5_estrelas_primeiro(self, api_client, avaliar):
        quatro_recente = avaliar(4, dia=10)
        cinco_antiga = avaliar(5, dia=1)
        cinco_recente = avaliar(5, dia=5)
        avaliar(3, dia=12)
        avaliar(1, dia=13)

        res = api_client.get(DESTAQUES)

        assert res.status_code == 200
        assert [a["id"] for a in res.data] == [cinco_recente.id, cinco_antiga.id, quatro_recente.id]

    def test_ignora_sem_comentario_e_passeio_inativo(self, api_client, avaliar, passeio, lugar, categoria):
        from turismo.models import Passeio

        inativo = Passeio.objects.create(nome="Antigo", descricao="x", preco="10.00", ativo=False,
                                         categoria=categoria, lugar=lugar)
        avaliar(5, comentario=None)
        avaliar(5, comentario="   ")
        avaliar(5, alvo=inativo)
        valida = avaliar(4)

        assert [a["id"] for a in api_client.get(DESTAQUES).data] == [valida.id]

    def test_limite_de_destaques(self, api_client, avaliar):
        from interacoes.views.avaliacao_passeio_view import MAX_DESTAQUES

        for dia in range(1, MAX_DESTAQUES + 3):
            avaliar(5, dia=dia)

        assert len(api_client.get(DESTAQUES).data) == MAX_DESTAQUES

    def test_destaque_traz_o_passeio_e_nada_de_quem_avaliou(self, api_client, avaliar, passeio):
        avaliar(5, nome="Maria Clara", sobrenome="Souza")

        [destaque] = api_client.get(DESTAQUES).data

        assert destaque["passeio"] == {"id": passeio.id, "nome": passeio.nome}
        assert set(destaque) == {"id", "nota", "comentario", "passeio", "criado_em"}


# ─── PRIVACIDADE DAS AVALIAÇÕES PÚBLICAS ──────────────────────────────────────

@pytest.mark.django_db
class TestAvaliacoesPublicasSemDadosDoAutor:
    """Rotas abertas a qualquer visitante não podem expor e-mail nem nome de quem avaliou."""

    @pytest.fixture
    def autor(self):
        from core.models import Usuario
        return Usuario.objects.create_user(email="segredo.autora@test.com", password="Senha@1234",
                                           first_name="Clarice", last_name="Lispector")

    def sem_dados_do_autor(self, dados, autor):
        texto = str(dados)
        for dado in (autor.email, autor.first_name, autor.last_name):
            assert dado not in texto
        for item in dados:
            assert "usuario" not in item

    def test_avaliacoes_de_passeio(self, api_client, autor, passeio):
        AvaliacaoPasseio.objects.create(usuario=autor, passeio=passeio, nota=5, comentario="Lindo!")
        res = api_client.get(f"/api/interacoes/avaliacoes/passeios/{passeio.id}/")
        assert res.status_code == 200 and len(res.data) == 1
        assert res.data[0]["comentario"] == "Lindo!"
        self.sem_dados_do_autor(res.data, autor)

    def test_destaques(self, api_client, autor, passeio):
        AvaliacaoPasseio.objects.create(usuario=autor, passeio=passeio, nota=5, comentario="Lindo!")
        res = api_client.get(DESTAQUES)
        assert len(res.data) == 1
        self.sem_dados_do_autor(res.data, autor)

    def test_avaliacoes_de_lugar(self, api_client, autor, lugar):
        AvaliacaoLugar.objects.create(usuario=autor, lugar=lugar, nota=5, comentario="Lindo!",
                                      seguranca=5, acessibilidade=5, limpeza=5, custo_beneficio=5)
        res = api_client.get(f"/api/interacoes/avaliacoes/lugares/{lugar.id}/")
        assert res.status_code == 200 and len(res.data) == 1
        assert res.data[0]["seguranca"] == 5
        self.sem_dados_do_autor(res.data, autor)

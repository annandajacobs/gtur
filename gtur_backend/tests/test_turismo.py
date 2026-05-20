import pytest
from faker import Faker
from decimal import Decimal

from turismo.models import Categoria, Lugar, Passeio, Combo

fake = Faker("pt_BR")


# ─── CATEGORIA ────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestCategoriaModel:
    def test_criar_categoria(self):
        cat = Categoria.objects.create(nome="Praia")
        assert cat.nome == "Praia"
        assert cat.criado_em is not None

    def test_str_retorna_nome(self):
        cat = Categoria.objects.create(nome="Cultura")
        assert str(cat) == "Cultura"

    def test_nome_unico(self):
        Categoria.objects.create(nome="Unico")
        with pytest.raises(Exception):
            Categoria.objects.create(nome="Unico")


@pytest.mark.django_db
class TestCategoriaView:
    url = "/api/turismo/categorias/"

    def test_listar_categorias(self, api_client, categoria):
        res = api_client.get(self.url)
        assert res.status_code == 200
        assert len(res.data) >= 1

    def test_listar_categorias_retorna_lista(self, api_client):
        res = api_client.get(self.url)
        assert isinstance(res.data, list)


# ─── LUGAR ────────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestLugarModel:
    def test_criar_lugar(self, categoria):
        lugar = Lugar.objects.create(
            nome="Praia do Francês",
            descricao="Bela praia",
            endereco="Marechal Deodoro, AL",
            latitude=-9.66,
            longitude=-35.73,
            categoria=categoria,
        )
        assert lugar.id is not None
        assert lugar.nome == "Praia do Francês"

    def test_str_retorna_nome(self, lugar):
        assert str(lugar) == lugar.nome

    def test_lugar_tem_categoria(self, lugar, categoria):
        assert lugar.categoria == categoria

    def test_criado_em_preenchido(self, lugar):
        assert lugar.criado_em is not None


@pytest.mark.django_db
class TestLugarView:
    def test_listar_lugares(self, api_client, lugar):
        res = api_client.get("/api/turismo/lugares/")
        assert res.status_code == 200
        assert len(res.data) >= 1

    def test_buscar_lugar_por_id(self, api_client, lugar):
        res = api_client.get(f"/api/turismo/lugares/{lugar.id}/")
        assert res.status_code == 200
        assert res.data["nome"] == lugar.nome

    def test_buscar_lugar_inexistente(self, api_client):
        res = api_client.get("/api/turismo/lugares/99999/")
        assert res.status_code == 404

    def test_listar_lugares_por_categoria(self, api_client, lugar, categoria):
        res = api_client.get(f"/api/turismo/lugares/categoria/{categoria.id}/")
        assert res.status_code == 200
        assert any(l["id"] == lugar.id for l in res.data)

    def test_listar_lugares_categoria_inexistente(self, api_client, db):
        res = api_client.get("/api/turismo/lugares/categoria/99999/")
        assert res.status_code in [200, 404]


# ─── PASSEIO ──────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestPasseioModel:
    def test_criar_passeio(self, lugar, categoria):
        p = Passeio.objects.create(
            nome="Passeio de Buggy",
            descricao="Aventura nas dunas",
            preco=Decimal("120.00"),
            ativo=True,
            categoria=categoria,
            lugar=lugar,
        )
        assert p.id is not None
        assert p.preco == Decimal("120.00")

    def test_str_retorna_nome(self, passeio):
        assert str(passeio) == passeio.nome

    def test_passeio_ativo_por_padrao(self, lugar, categoria):
        p = Passeio.objects.create(
            nome="Passeio Teste",
            descricao="Desc",
            preco=Decimal("100.00"),
            categoria=categoria,
            lugar=lugar,
        )
        assert p.ativo is True

    def test_preco_atual_sem_promocao(self, passeio):
        assert passeio.preco_atual == passeio.preco

    def test_tem_promocao_ativa_false_sem_promocao(self, passeio):
        assert passeio.tem_promocao_ativa is False

    def test_promocao_ativa_none_sem_promocao(self, passeio):
        assert passeio.promocao_ativa is None

    def test_criado_em_preenchido(self, passeio):
        assert passeio.criado_em is not None

    def test_atualizado_em_preenchido(self, passeio):
        assert passeio.atualizado_em is not None


@pytest.mark.django_db
class TestPasseioView:
    def test_listar_passeios(self, api_client, passeio):
        res = api_client.get("/api/turismo/passeios/")
        assert res.status_code == 200
        assert len(res.data) >= 1

    def test_buscar_passeio_por_id(self, api_client, passeio):
        res = api_client.get(f"/api/turismo/passeios/{passeio.id}/")
        assert res.status_code == 200
        assert res.data["nome"] == passeio.nome

    def test_buscar_passeio_inexistente(self, api_client):
        res = api_client.get("/api/turismo/passeios/99999/")
        assert res.status_code == 404

    def test_listar_passeios_por_categoria(self, api_client, passeio, categoria):
        res = api_client.get(f"/api/turismo/passeios/categoria/{categoria.id}/")
        assert res.status_code == 200
        assert any(p["id"] == passeio.id for p in res.data)

    def test_listar_passeios_categoria_inexistente(self, api_client, db):
        res = api_client.get("/api/turismo/passeios/categoria/99999/")
        assert res.status_code in [200, 404]


# ─── COMBO ────────────────────────────────────────────────────────────────────

@pytest.fixture
def combo(db, passeio):
    c = Combo.objects.create(
        nome="Combo Praia Total",
        descricao="Pacote completo de praia",
    )
    c.passeios.add(passeio)
    return c


@pytest.mark.django_db
class TestComboModel:
    def test_criar_combo(self, passeio):
        c = Combo.objects.create(
            nome="Combo Teste",
            descricao="Desc",
        )
        c.passeios.add(passeio)
        assert c.id is not None
        assert c.passeios.count() == 1

    def test_str_retorna_nome(self, combo):
        assert str(combo) == combo.nome

    def test_ativo_por_padrao(self, combo):
        assert combo.ativo is True

    def test_preco_original_soma_passeios(self, combo, passeio):
        assert combo.preco_original == Decimal(str(passeio.preco))

    def test_preco_atual_sem_promocao(self, combo, passeio):
        assert combo.preco_atual == Decimal(str(passeio.preco))

    def test_tem_promocao_ativa_false(self, combo):
        assert combo.tem_promocao_ativa is False

    def test_promocao_ativa_none(self, combo):
        assert combo.promocao_ativa is None


@pytest.mark.django_db
class TestComboView:
    def test_listar_combos(self, api_client, combo):
        res = api_client.get("/api/turismo/combos/")
        assert res.status_code == 200
        assert len(res.data) >= 1

    def test_buscar_combo_por_id(self, api_client, combo):
        res = api_client.get(f"/api/turismo/combos/{combo.id}/")
        assert res.status_code == 200
        assert res.data["nome"] == combo.nome

    def test_buscar_combo_inexistente(self, api_client):
        res = api_client.get("/api/turismo/combos/99999/")
        assert res.status_code == 404
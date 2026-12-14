from datetime import date, time
from decimal import Decimal
from unittest.mock import Mock, patch

import pytest
import requests
from django.core.cache import cache
from django.core.management import CommandError, call_command

from turismo.models import Mare
from turismo.services.mare_service import ErroServicoMare, importar_mes

URL = "/api/turismo/mare/"
REQUESTS_GET = "turismo.services.mare_service.requests.get"

# As marés se alternam, mas cada dia pode começar por uma alta ou por uma baixa:
# o dia 3 começa com maré baixa.
JANEIRO = {
    "year": 2026,
    "months": [
        {
            "month": 1,
            "days": [
                {"day": 1, "hours": [
                    {"hour": "01:42:00", "level": 1.88},
                    {"hour": "08:04:00", "level": 0.31},
                    {"hour": "14:04:00", "level": 1.89},
                    {"hour": "20:31:00", "level": -0.03},
                ]},
                {"day": 2, "hours": [
                    {"hour": "02:50:00", "level": 1.95},
                    {"hour": "09:10:00", "level": 0.25},
                    {"hour": "15:20:00", "level": 1.90},
                ]},
                {"day": 3, "hours": [
                    {"hour": "00:10:00", "level": 0.20},
                    {"hour": "06:30:00", "level": 1.92},
                ]},
            ],
        }
    ],
}


def resposta(status=200, tabua=JANEIRO, headers=None):
    return Mock(status_code=status, headers=headers or {},
                json=Mock(return_value={"data": [tabua], "total": 1}))


@pytest.fixture(autouse=True)
def limpar_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.mark.django_db
class TestImportarMes:
    def test_grava_as_mares_com_o_tipo_certo(self):
        with patch(REQUESTS_GET, return_value=resposta()) as get:
            ano, quantidade = importar_mes("al01", 1)

        assert (ano, quantidade) == (2026, 9)
        assert "/tabua-mare/al01/1/" in get.call_args.args[0]

        tipos = list(Mare.objects.order_by("data", "hora").values_list("tipo", flat=True))
        assert tipos == ["alta", "baixa"] * 4 + ["alta"]

        negativa = Mare.objects.get(data=date(2026, 1, 1), hora=time(20, 31))
        assert negativa.altura == Decimal("-0.03")

    def test_ignora_dia_repetido_pela_api(self):
        dias = JANEIRO["months"][0]["days"]
        com_repeticao = {"year": 2026, "months": [{"month": 1, "days": dias + [dias[1]]}]}

        with patch(REQUESTS_GET, return_value=resposta(tabua=com_repeticao)):
            _, quantidade = importar_mes("al01", 1)

        assert quantidade == 9

    def test_importar_de_novo_substitui_sem_duplicar(self):
        with patch(REQUESTS_GET, return_value=resposta()):
            importar_mes("al01", 1)
            importar_mes("al01", 1)

        assert Mare.objects.count() == 9

    @pytest.mark.parametrize("falha", [
        resposta(status=503),
        requests.Timeout("demorou"),
        Mock(status_code=200, json=Mock(side_effect=ValueError)),
        resposta(tabua={"year": 2026, "months": []}),
    ])
    def test_falhas_da_api_viram_erro_do_servico(self, falha):
        kwargs = {"side_effect": falha} if isinstance(falha, Exception) else {"return_value": falha}
        with patch(REQUESTS_GET, **kwargs):
            with pytest.raises(ErroServicoMare):
                importar_mes("al01", 1)

        assert Mare.objects.count() == 0


@pytest.mark.django_db
class TestComandoImportarMare:
    def test_importa_os_meses_pedidos(self, capsys):
        with patch(REQUESTS_GET, return_value=resposta()) as get:
            call_command("importar_mare", "--meses", "1", "--pausa", "0")

        assert get.call_count == 1
        assert Mare.objects.count() == 9
        assert "Mês 01/2026: 9 marés" in capsys.readouterr().out

    def test_espera_quando_a_api_pede_e_tenta_de_novo(self):
        limite = resposta(status=429, headers={"Retry-After": "7"})
        with patch(REQUESTS_GET, side_effect=[limite, resposta()]), \
             patch("turismo.management.commands.importar_mare.time.sleep") as sleep:
            call_command("importar_mare", "--meses", "1", "--pausa", "0")

        sleep.assert_called_once_with(7)
        assert Mare.objects.count() == 9

    def test_desiste_do_mes_se_o_limite_continua(self):
        limite = resposta(status=429, headers={"Retry-After": "abc"})
        with patch(REQUESTS_GET, return_value=limite), \
             patch("turismo.management.commands.importar_mare.time.sleep") as sleep:
            with pytest.raises(CommandError, match="--meses 1"):
                call_command("importar_mare", "--meses", "1", "--pausa", "0")

        assert [c.args[0] for c in sleep.call_args_list] == [60, 60]

    def test_continua_depois_de_uma_falha_e_avisa_no_fim(self):
        with patch(REQUESTS_GET, side_effect=[resposta(status=503), resposta()]):
            with pytest.raises(CommandError, match="--meses 2"):
                call_command("importar_mare", "--meses", "2", "1", "--pausa", "0")

        assert Mare.objects.count() == 9


@pytest.mark.django_db
class TestMareView:
    def test_le_do_banco_sem_chamar_a_api(self, api_client):
        Mare.objects.create(porto="al01", data=date(2026, 1, 1), hora=time(8, 4),
                            altura=Decimal("0.31"), tipo="baixa")

        with patch(REQUESTS_GET) as get:
            res = api_client.get(URL, {"data": "2026-01-01"})

        get.assert_not_called()
        assert res.status_code == 200
        assert res.data["porto"] == "al01"
        assert res.data["data"] == "2026-01-01"
        assert res.data["mares"] == [{"hora": "08:04", "altura": 0.31, "tipo": "baixa"}]

    def test_importa_o_mes_quando_ainda_nao_tem_no_banco(self, api_client):
        with patch(REQUESTS_GET, return_value=resposta()) as get:
            res = api_client.get(URL, {"data": "2026-01-03"})

        get.assert_called_once()
        assert res.status_code == 200
        assert res.data["mares"] == [
            {"hora": "00:10", "altura": 0.2, "tipo": "baixa"},
            {"hora": "06:30", "altura": 1.92, "tipo": "alta"},
        ]

    def test_api_fora_do_ar_responde_503_e_nao_tenta_de_novo_em_seguida(self, api_client):
        with patch(REQUESTS_GET, side_effect=requests.ConnectionError) as get:
            primeira = api_client.get(URL, {"data": "2026-01-01"})
            segunda = api_client.get(URL, {"data": "2026-01-01"})

        assert primeira.status_code == 503
        assert segunda.status_code == 404
        assert get.call_count == 1

    def test_data_invalida(self, api_client):
        res = api_client.get(URL, {"data": "13/12/2026"})
        assert res.status_code == 400

    def test_sem_data_usa_hoje(self, api_client):
        with patch("turismo.views.mare_view.timezone.localdate", return_value=date(2026, 1, 1)), \
             patch(REQUESTS_GET, return_value=resposta()):
            res = api_client.get(URL)

        assert res.status_code == 200
        assert res.data["data"] == "2026-01-01"

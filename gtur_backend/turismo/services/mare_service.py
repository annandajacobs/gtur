from datetime import date
import requests as http_requests


class ErroServicoMare(Exception):
    pass


class TimeoutServicoMare(Exception):
    pass


def buscar_mare_por_localizacao(lat, lon, estado):
    hoje = date.today()

    url = (
        f"https://tabuamare.devtu.qzz.io/api/v1/geo-tabua-mare/"
        f"[{lat},{lon}]/{estado.upper()}/{hoje.month}/[{hoje.day}]"
    )

    try:
        response = http_requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json",
            },
            timeout=7,
        )

        if response.status_code != 200:
            raise ErroServicoMare()

        return response.json()

    except http_requests.exceptions.Timeout:
        raise TimeoutServicoMare()

    except Exception:
        raise ErroServicoMare()
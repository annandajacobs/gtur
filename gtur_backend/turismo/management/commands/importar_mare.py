import time

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from turismo.services.mare_service import ErroServicoMare, LimiteDaApiMare, importar_mes

TENTATIVAS_POR_MES = 3
ESPERA_MAXIMA = 120


class Command(BaseCommand):
    help = (
        "Baixa a tábua de marés da Marinha (via tabuamare.api.br) para o banco, mês a mês. "
        "A API só tem o ano corrente: rode de novo quando ela publicar o ano seguinte."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--porto",
            default=settings.MARE_PORTO_PADRAO,
            help="Código do porto (padrão: %(default)s, Porto de Maceió).",
        )
        parser.add_argument(
            "--meses",
            type=int,
            nargs="+",
            choices=range(1, 13),
            default=list(range(1, 13)),
            metavar="MES",
            help="Meses a importar, de 1 a 12 (padrão: todos).",
        )
        parser.add_argument(
            "--pausa",
            type=float,
            default=1.0,
            help="Segundos de espera entre as chamadas à API (padrão: %(default)s).",
        )

    def handle(self, *args, porto, meses, pausa, **options):
        falhas = []

        for i, mes in enumerate(meses):
            if i and pausa:
                time.sleep(pausa)

            try:
                ano, quantidade = self._importar_com_espera(porto, mes)
            except ErroServicoMare as erro:
                falhas.append(mes)
                self.stderr.write(f"Mês {mes:02d}: {erro}")
                continue

            self.stdout.write(f"Mês {mes:02d}/{ano}: {quantidade} marés")

        if falhas:
            meses_falhos = " ".join(str(mes) for mes in falhas)
            raise CommandError(
                f"Não foi possível importar {len(falhas)} mês(es). "
                f"Tente de novo com: python manage.py importar_mare --meses {meses_falhos}"
            )

        self.stdout.write(self.style.SUCCESS(f"Tábua de marés do porto {porto} importada."))

    def _importar_com_espera(self, porto, mes):
        """Importa o mês; se a API pedir para esperar, espera e tenta de novo."""
        for tentativa in range(1, TENTATIVAS_POR_MES + 1):
            try:
                return importar_mes(porto, mes)
            except LimiteDaApiMare as erro:
                if tentativa == TENTATIVAS_POR_MES:
                    raise
                espera = min(erro.espera, ESPERA_MAXIMA)
                self.stdout.write(f"Mês {mes:02d}: limite da API atingido, aguardando {espera} s...")
                time.sleep(espera)

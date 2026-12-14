import json
import time

from django.core.management.base import BaseCommand, CommandError

from turismo.services.avaliacao_assistente import CASOS, avaliar_caso
from turismo.services.llm import ClienteGemini, ErroLLM


class Command(BaseCommand):
    help = (
        "Roda os casos de avaliação do assistente com o modelo de verdade e mostra quais passaram. "
        "Gasta cota do Gemini: cada caso faz de 1 a 8 chamadas ao modelo."
    )

    def add_arguments(self, parser):
        parser.add_argument("--casos", nargs="+", metavar="ID",
                            help=f"Só estes casos. Disponíveis: {', '.join(c.id for c in CASOS)}.")
        parser.add_argument("--repeticoes", type=int, default=1,
                            help="Quantas vezes rodar cada caso: o modelo varia (padrão: %(default)s).")
        parser.add_argument("--pausa", type=float, default=10.0,
                            help="Segundos entre mensagens, para respeitar o limite por minuto (padrão: %(default)s).")
        parser.add_argument("--saida", metavar="ARQUIVO.json",
                            help="Salva o resultado detalhado, com o texto e as ferramentas de cada resposta.")

    def handle(self, *args, casos, repeticoes, pausa, saida, **options):
        selecionados = CASOS
        if casos:
            desconhecidos = set(casos) - {c.id for c in CASOS}
            if desconhecidos:
                raise CommandError(f"Caso(s) inexistente(s): {', '.join(sorted(desconhecidos))}.")
            selecionados = [c for c in CASOS if c.id in casos]

        try:
            ClienteGemini()
        except ErroLLM as erro:
            raise CommandError(str(erro))

        resultados = []
        for rodada in range(repeticoes):
            for i, caso in enumerate(selecionados):
                if (rodada or i) and pausa:
                    time.sleep(pausa)
                resultado = avaliar_caso(caso, ClienteGemini, pausa)
                resultados.append(resultado)
                self._mostrar(resultado)

        passaram = sum(r.passou for r in resultados)
        tokens = sum(r.tokens_entrada for r in resultados), sum(r.tokens_saida for r in resultados)
        estilo = self.style.SUCCESS if passaram == len(resultados) else self.style.WARNING
        self.stdout.write(estilo(
            f"\n{passaram}/{len(resultados)} passaram · tokens de entrada {tokens[0]}, de saída {tokens[1]}"
        ))

        if saida:
            with open(saida, "w", encoding="utf-8") as arquivo:
                json.dump([self._detalhes(r) for r in resultados], arquivo, ensure_ascii=False, indent=2, default=str)
            self.stdout.write(f"Detalhes em {saida}")

    def _mostrar(self, r):
        if r.erro:
            self.stdout.write(self.style.ERROR(f"ERRO  {r.caso.id}: {r.erro}"))
            return
        marca = self.style.SUCCESS("OK   ") if r.passou else self.style.ERROR("FALHA")
        self.stdout.write(f"{marca} {r.caso.id} ({r.segundos:.1f} s)")
        for falha in r.falhas:
            self.stdout.write(f"      - {falha}")
        if not r.passou:
            self.stdout.write(f"      resposta: {r.resposta.texto}")

    def _detalhes(self, r):
        resposta = r.resposta
        return {
            "caso": r.caso.id,
            "passou": r.passou,
            "erro": r.erro,
            "falhas": r.falhas,
            "segundos": round(r.segundos, 1),
            "tokens": {"entrada": r.tokens_entrada, "saida": r.tokens_saida},
            "texto": resposta.texto if resposta else None,
            "ferramentas": [{k: v for k, v in c.items() if k != "resultado"} for c in resposta.ferramentas]
            if resposta else [],
            "cards": [p["nome"] for p in resposta.passeios] if resposta else [],
            "pedido": resposta.pedido["passeio"]["nome"] if resposta and resposta.pedido else None,
        }

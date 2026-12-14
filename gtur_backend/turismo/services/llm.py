"""Acesso ao modelo de linguagem.

Tudo que é específico do Gemini fica neste arquivo. O resto do código só conhece
ClienteGemini (por meio dos métodos abaixo), RespostaLLM, ChamadaFerramenta e os erros.
Para trocar de provedor, basta escrever outra classe com os mesmos métodos.

Os itens do histórico (mensagens do usuário, do modelo e resultados de ferramentas)
são opacos para o resto do código: são guardados com para_json() e lidos com de_json().
Isso preserva o que o provedor precisa entre os turnos, como as assinaturas de
raciocínio que o Gemini exige junto das chamadas de função.
"""

from dataclasses import dataclass, field

import httpx
from django.conf import settings
from google import genai
from google.genai import errors, types

TIMEOUT_MS = 30_000


class ErroLLM(Exception):
    """Falha ao falar com o modelo (configuração, rede, erro do servidor)."""


class LimiteLLM(ErroLLM):
    """Cota ou limite de requisições do modelo atingido (HTTP 429)."""


@dataclass
class ChamadaFerramenta:
    nome: str
    argumentos: dict
    id: str | None = None


@dataclass
class RespostaLLM:
    texto: str
    chamadas: list[ChamadaFerramenta] = field(default_factory=list)
    item: object = None  # a mensagem do modelo, no formato do provedor, para o histórico
    tokens_entrada: int = 0
    tokens_saida: int = 0


class ClienteGemini:
    def __init__(self, api_key=None, modelo=None, cliente=None):
        api_key = api_key or settings.GEMINI_API_KEY
        if not api_key and cliente is None:
            raise ErroLLM("GEMINI_API_KEY não está configurada no .env.")

        self.modelo = modelo or settings.GEMINI_MODEL
        self._cliente = cliente or genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=TIMEOUT_MS,
                # Repete uma vez em erro do servidor; em 429 não, para cair logo no plano B.
                retry_options=types.HttpRetryOptions(attempts=2, http_status_codes=[500, 502, 503, 504]),
            ),
        )

    # ─── histórico ────────────────────────────────────────────────────────────

    def mensagem_usuario(self, texto):
        return types.Content(role="user", parts=[types.Part.from_text(text=texto)])

    def resposta_em_texto(self, texto):
        """Uma resposta do modelo só com texto, para fechar o turno no histórico."""
        return types.Content(role="model", parts=[types.Part.from_text(text=texto)])

    def resultados_ferramentas(self, resultados):
        """resultados: lista de (ChamadaFerramenta, dict com o resultado)."""
        return types.Content(
            role="user",
            parts=[
                types.Part.from_function_response(name=chamada.nome, id=chamada.id, response=resultado)
                for chamada, resultado in resultados
            ],
        )

    def para_json(self, item):
        return item.model_dump(mode="json", exclude_none=True)

    def de_json(self, dados):
        return types.Content.model_validate(dados)

    # ─── geração ──────────────────────────────────────────────────────────────

    def gerar(self, historico, sistema, ferramentas, permitir_ferramentas=True):
        """Pede a próxima resposta ao modelo.

        ferramentas: lista de {"nome", "descricao", "parametros" (JSON Schema)}.
        permitir_ferramentas=False obriga o modelo a responder em texto.
        """
        config = types.GenerateContentConfig(
            system_instruction=sistema,
            # O loop é nosso: o SDK não executa funções sozinho.
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        if ferramentas:
            config.tools = [
                types.Tool(function_declarations=[
                    types.FunctionDeclaration(
                        name=f["nome"],
                        description=f["descricao"],
                        parameters_json_schema=f["parametros"],
                    )
                    for f in ferramentas
                ])
            ]
            config.tool_config = types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode=types.FunctionCallingConfigMode.AUTO if permitir_ferramentas
                    else types.FunctionCallingConfigMode.NONE,
                )
            )

        try:
            resposta = self._cliente.models.generate_content(model=self.modelo, contents=historico, config=config)
        except errors.APIError as erro:
            if erro.code == 429:
                raise LimiteLLM("Limite de uso do Gemini atingido.") from erro
            raise ErroLLM(f"O Gemini respondeu {erro.code}: {erro.message}") from erro
        except httpx.HTTPError as erro:
            raise ErroLLM(f"Falha de rede ao falar com o Gemini: {erro}") from erro

        candidato = resposta.candidates[0] if resposta.candidates else None
        if candidato is None or candidato.content is None:
            motivo = getattr(candidato, "finish_reason", None) or getattr(resposta.prompt_feedback, "block_reason", None)
            raise ErroLLM(f"O Gemini não devolveu resposta (motivo: {motivo}).")

        conteudo = candidato.content
        conteudo.role = conteudo.role or "model"
        partes = conteudo.parts or []
        uso = resposta.usage_metadata

        return RespostaLLM(
            texto="".join(p.text for p in partes if p.text and not p.thought).strip(),
            chamadas=[
                ChamadaFerramenta(nome=p.function_call.name, argumentos=dict(p.function_call.args or {}),
                                  id=p.function_call.id)
                for p in partes if p.function_call
            ],
            item=conteudo,
            tokens_entrada=(uso.prompt_token_count or 0) if uso else 0,
            tokens_saida=((uso.candidates_token_count or 0) + (uso.thoughts_token_count or 0)) if uso else 0,
        )

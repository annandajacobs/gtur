from sentence_transformers import SentenceTransformer
import numpy as np
import json
import os

_model = None
_dados = None
_embeddings_matrix = None


_vetores_por_passeio = {}


def _modelo():
    global _model

    if _model is None:
        print("Carregando modelo de recomendação...")
        _model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

    return _model


def _carregar():
    global _dados, _embeddings_matrix

    _modelo()

    if _dados is None:
        caminho = os.path.join(
            os.path.dirname(__file__), '..', '..', 'embeddings.json'
        )
        with open(os.path.abspath(caminho), 'r', encoding='utf-8') as f:
            _dados = json.load(f)
        _embeddings_matrix = np.array([d["embedding"] for d in _dados])
        print("Embeddings carregados")


def recomendar(busca: str, top_k: int = 3, score_minimo: float = 0.4):
    _carregar()

    vetor_busca = _model.encode(busca)

    resultados = []
    for i, dado in enumerate(_dados):
        a, b = vetor_busca, _embeddings_matrix[i]
        score = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
        resultados.append({"id": dado["id"], "nome": dado["nome"], "score": score})

    resultados.sort(key=lambda x: x["score"], reverse=True)
    return [r for r in resultados[:top_k] if r["score"] >= score_minimo]


def pontuar_semelhanca(busca, passeios):
    """Semelhança (de -1 a 1) entre a busca e cada passeio, na mesma ordem.

    Usa o texto atual do passeio no banco e guarda o vetor em memória até o
    passeio ser editado, então não depende do embeddings.json estar atualizado.
    """
    modelo = _modelo()

    faltando = [p for p in passeios if (p.id, p.atualizado_em) not in _vetores_por_passeio]
    if faltando:
        vetores = modelo.encode([f"{p.nome}. {p.descricao}" for p in faltando])
        for passeio, vetor in zip(faltando, vetores):
            _vetores_por_passeio[(passeio.id, passeio.atualizado_em)] = vetor

    vetor_busca = modelo.encode(busca)
    return [
        float(np.dot(vetor_busca, v) / (np.linalg.norm(vetor_busca) * np.linalg.norm(v)))
        for v in (_vetores_por_passeio[(p.id, p.atualizado_em)] for p in passeios)
    ]

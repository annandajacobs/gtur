from sentence_transformers import SentenceTransformer
import numpy as np
import json
import os

_model = None
_dados = None
_embeddings_matrix = None


def _carregar():
    global _model, _dados, _embeddings_matrix

    if _model is None:
        print("Carregando modelo de recomendação...")
        _model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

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
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


MODELO_EMBEDDING = "paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=1)
def _get_modelo():
    return SentenceTransformer(MODELO_EMBEDDING)


def gerar_embedding(texto: str) -> list[float]:

    vetor = _get_modelo().encode(texto, normalize_embeddings=True)
    return vetor.tolist()


def similaridade_coseno(vetor_a: list[float], vetor_b: list[float]) -> float:
    a, b = np.array(vetor_a), np.array(vetor_b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))


def buscar_similares(texto_novo: str, registros: list[dict], top_k: int = 3, limiar: float = 0.5):

    if not registros:
        return []

    vetor_novo = gerar_embedding(texto_novo)

    candidatos = []
    for reg in registros:
        if not reg.get("embedding"):
            continue
        score = similaridade_coseno(vetor_novo, reg["embedding"])
        if score >= limiar:
            candidatos.append((score, reg))

    candidatos.sort(key=lambda x: x[0], reverse=True)
    return [{"score": round(score, 3), **reg} for score, reg in candidatos[:top_k]]

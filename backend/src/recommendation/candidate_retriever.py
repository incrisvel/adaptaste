from collections import Counter

import numpy as np

from nlp import artifacts
from nlp.preprocessing import preprocess
from nlp.representations import bert_embeddings
from recommendation.strategies import lexical_search, semantic_search

MAX_DOCUMENTS_PER_PLACE = 3
DESCRIPTION_DOCUMENTS_PER_PLACE = 1

CORPORA = ("description", "review")
REPRESENTATIONS = ("bert", "tfidf")
REPRESENTATION_WEIGHTS = {"bert": 0.5, "tfidf": 0.5}


def encode_query(query: str) -> dict:
    """Uma codificação por consulta; os dois mecanismos de cada tipo reaproveitam."""
    if not query.strip():
        raise ValueError("consulta vazia")

    return {
        "raw": query,
        "lemmatized": preprocess(query)["lemmatized"],
        "bert": bert_embeddings([query])[0],
    }


def documents(
    order: np.ndarray,
    scores: np.ndarray,
    index: list[dict],
    limit: int = MAX_DOCUMENTS_PER_PLACE,
) -> list[dict]:
    """Documentos do ranking, no máximo `limit` por estabelecimento.

    `position` é a posição no ranking completo do mecanismo, não a posição na lista
    devolvida: é ela que mede o quanto o documento é relevante.
    """
    total_places = len({entry["place_id"] for entry in index})
    per_place: Counter = Counter()
    selected = []

    for position, (row, score) in enumerate(zip(order, scores), start=1):
        entry = index[row]
        place_id = entry["place_id"]

        if per_place[place_id] >= limit:
            continue

        per_place[place_id] += 1
        selected.append({
            "doc_id": entry.get("id", place_id),
            "place_id": place_id,
            "position": position,
            "score": float(score),
        })

        if len(selected) == total_places * limit:
            break

    return selected


def check_alignment(label: str, index: list[dict], rows: int) -> None:
    if len(index) != rows:
        raise ValueError(
            f"artefatos de {label} desalinhados: índice={len(index)}, matriz={rows}"
        )


def _min_max(scores: dict[int, float]) -> dict[int, float]:
    if not scores:
        return {}

    lowest = min(scores.values())
    highest = max(scores.values())

    if highest == lowest:
        return {row: 1.0 if highest > 0 else 0.0 for row in scores}

    return {
        row: (score - lowest) / (highest - lowest)
        for row, score in scores.items()
    }


def fuse_representations(
    rankings: dict[str, tuple[np.ndarray, np.ndarray]],
    weights: dict[str, float] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Funde as representações de um mesmo corpus por score normalizado.

    BERT e TF-IDF produzem similaridades de cosseno, mas com distribuições
    diferentes. Normalizar cada uma antes da soma evita que uma representação
    domine a outra apenas por ter scores maiores.
    """
    weights = weights or REPRESENTATION_WEIGHTS
    normalized = {
        name: _min_max({
            int(row): float(score)
            for row, score in zip(order, scores)
        })
        for name, (order, scores) in rankings.items()
    }

    rows = set().union(*(scores.keys() for scores in normalized.values()))
    total_weight = sum(weights[name] for name in normalized)

    if not rows or not total_weight:
        return np.array([], dtype=int), np.array([], dtype=float)

    combined = {
        row: sum(
            weights[name] * normalized[name].get(row, 0.0)
            for name in normalized
        ) / total_weight
        for row in rows
    }
    # Scores zero não têm evidência: saem do ranking em vez de virar candidato.
    relevant = {row: score for row, score in combined.items() if score > 0}

    order = np.array(
        sorted(relevant, key=lambda row: (-relevant[row], row)),
        dtype=int,
    )
    scores = np.array([relevant[row] for row in order], dtype=float)

    return order, scores


def _collect_ranking(
    corpus: str,
    encoded: dict,
) -> tuple[list[dict], dict[str, tuple[np.ndarray, np.ndarray]]]:
    if corpus == "description":
        index = artifacts.load_place_index()
        if not index:
            return index, {}
        check_alignment(
            "descrições", index, artifacts.load_description_embeddings().shape[0]
        )
        rankings = {
            "bert": semantic_search.ranking(
                encoded, artifacts.load_description_embeddings()
            ),
        }
        if encoded["lemmatized"]:
            matrix = artifacts.load_description_matrix()
            check_alignment("descrições", index, matrix.shape[0])
            rankings["tfidf"] = lexical_search.ranking(
                encoded, artifacts.load_description_vectorizer(), matrix
            )
    elif corpus == "review":
        index = artifacts.load_review_index()
        if not index:
            return index, {}
        check_alignment(
            "reviews", index, artifacts.load_bert_embeddings().shape[0]
        )
        rankings = {
            "bert": semantic_search.ranking(
                encoded, artifacts.load_bert_embeddings()
            ),
        }
        if encoded["lemmatized"]:
            matrix = artifacts.load_tfidf_matrix()
            check_alignment("reviews", index, matrix.shape[0])
            rankings["tfidf"] = lexical_search.ranking(
                encoded, artifacts.load_tfidf_vectorizer(), matrix
            )
    else:
        raise ValueError(f"corpus desconhecido: {corpus}")

    return index, rankings


def retrieve(corpus: str, encoded: dict) -> dict:
    """Um corpus: documentos fundidos, estabelecimentos com dado e motivo de skip."""
    index, rankings = _collect_ranking(corpus, encoded)
    available = {entry["place_id"] for entry in index}
    limit = (
        DESCRIPTION_DOCUMENTS_PER_PLACE
        if corpus == "description"
        else MAX_DOCUMENTS_PER_PLACE
    )

    if not index:
        return {
            "corpus": corpus,
            "documents": [],
            "place_ids_available": available,
            "skipped": "corpus vazio",
        }

    if not rankings:
        return {
            "corpus": corpus,
            "documents": [],
            "place_ids_available": available,
            "skipped": "consulta sem termos após normalização",
        }

    order, scores = fuse_representations(rankings)

    return {
        "corpus": corpus,
        "documents": documents(order, scores, index, limit),
        "place_ids_available": available,
        "skipped": None,
    }


def retrieve_all(encoded: dict) -> dict[str, dict]:
    return {corpus: retrieve(corpus, encoded) for corpus in CORPORA}

from collections import defaultdict

from recommendation.candidate_retriever import MAX_DOCUMENTS_PER_PLACE

RRF_K = 60


def _assign_positions(places: list[dict]) -> list[dict]:
    for position, place in enumerate(places, start=1):
        place["position"] = position
    return places


def description_place_ranking(documents: list[dict]) -> list[dict]:
    """Descrições já são um documento por estabelecimento: o ranking é direto."""
    seen: set[str] = set()
    places = []

    for document in sorted(documents, key=lambda item: item["position"]):
        place_id = document["place_id"]
        if place_id in seen:
            continue

        seen.add(place_id)
        places.append({
            "place_id": place_id,
            "score": document["score"],
            "documents": [document],
        })

    places.sort(key=lambda place: place["score"], reverse=True)
    return _assign_positions(places)


def review_place_ranking(documents: list[dict]) -> list[dict]:
    """Agrupa o ranking de reviews por estabelecimento.

    A contribuição satura em `MAX_DOCUMENTS_PER_PLACE` reviews: quantidade de
    avaliações deixa de ser vantagem depois da terceira. A soma dos scores das
    melhores reviews vira o score do estabelecimento.
    """
    grouped: dict[str, list[dict]] = defaultdict(list)

    for document in documents:
        grouped[document["place_id"]].append(document)

    places = []

    for place_id, place_documents in grouped.items():
        best = sorted(
            place_documents, key=lambda document: document["position"]
        )[:MAX_DOCUMENTS_PER_PLACE]
        places.append({
            "place_id": place_id,
            "score": sum(document["score"] for document in best),
            "documents": best,
        })

    places.sort(key=lambda place: place["score"], reverse=True)
    return _assign_positions(places)


def place_rankings(retrievals: dict[str, dict]) -> dict[str, dict]:
    """Cada corpus vira um único ranking de estabelecimentos."""
    return {
        corpus: {
            **result,
            "places": (
                description_place_ranking(result["documents"])
                if corpus == "description"
                else review_place_ranking(result["documents"])
            ),
        }
        for corpus, result in retrievals.items()
    }

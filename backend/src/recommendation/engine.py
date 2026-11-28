from asyncio import gather
from collections import Counter
from functools import cache

from domain.models.schedule import MealCategory, Weekday
from nlp.artifacts import load_review_index
from nlp.corpus import (
    document_texts,
    fetch_eating_conditions,
    place_metadata,
    place_names,
    top_rated_candidates,
)
from recommendation import candidate_retriever
from recommendation.dietary import dietary_suitability
from recommendation.opening_hours import is_open
from recommendation.ranking_service import fuse, prioritize, rerank
from recommendation.relevance_scorer import RRF_K, place_rankings

DEFAULT_PRIORITIES = {
    "dietary_suitability": 1,
    "distance": 1,
    "rating": 1,
    "meal_time": 1,
}


@cache
def _reviews_indexed() -> Counter:
    """Volume de avaliações por estabelecimento — diagnóstico de viés, não sinal de ranking."""
    return Counter(entry["place_id"] for entry in load_review_index())


async def recommend(
    query: str,
    k: int = 10,
    rrf_k: int = RRF_K,
    priorities: dict[str, int] | None = None,
    location: dict | None = None,
    eating_conditions: list[str] | None = None,
    preferences_text: str | None = None,
    meal_categories: list[MealCategory] | None = None,
    day_of_week: Weekday | None = None,
    time: str | None = None,
) -> list[dict]:
    """Estabelecimentos para a consulta, com as evidências de cada etapa."""
    search_query = query.strip() or (preferences_text or "").strip()

    if search_query:
        encoded = candidate_retriever.encode_query(search_query)
        retrievals = candidate_retriever.retrieve_all(encoded)
        rankings = place_rankings(retrievals)
        candidates = fuse(rankings, rrf_k)
        review_ids = [
            document["doc_id"] for document in retrievals["review"]["documents"]
        ]
    else:
        candidates = await top_rated_candidates(max(k * 5, 30))
        review_ids = []

    place_ids = [candidate["place_id"] for candidate in candidates]
    names, metadata, conditions, texts = await gather(
        place_names(place_ids),
        place_metadata(place_ids),
        fetch_eating_conditions(eating_conditions or []),
        document_texts(place_ids, review_ids),
    )
    dietary = dietary_suitability(texts, conditions, preferences_text)

    open_candidates = [
        candidate
        for candidate in candidates
        if time is None
        or is_open(
            metadata.get(candidate["place_id"], {}).get("opening_hours"),
            day_of_week,
            time,
        )
        is not False
    ]

    ranked = rerank(open_candidates, names)
    ranked = prioritize(
        ranked,
        priorities or DEFAULT_PRIORITIES,
        metadata,
        dietary,
        meal_categories,
        time,
        location,
    )
    reviews_indexed = _reviews_indexed()

    for candidate in ranked:
        place = metadata.get(candidate["place_id"], {})
        candidate.update({
            "rating": place.get("rating"),
            "image_url": place.get("image_url"),
            "address": place.get("address"),
            "coordinates": place.get("coordinates"),
            "meal_categories": place.get("meal_categories"),
            "reviews_indexed": reviews_indexed[candidate["place_id"]],
        })

    return ranked[:k]

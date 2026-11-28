from math import asin, cos, radians, sin, sqrt

from domain.models.schedule import MealCategory
from recommendation.meal_time import meal_time_score, parse_hour
from recommendation.relevance_scorer import RRF_K

CORPUS_WEIGHTS = {
    "description": 1.0,
    "review": 1.0,
}


def fuse(
    results: dict[str, dict],
    k: int = RRF_K,
    weights: dict[str, float] | None = None,
) -> list[dict]:
    """RRF sobre os dois rankings finais de estabelecimentos.

    O denominador inclui todo corpus para o qual o estabelecimento tem dado,
    mesmo quando ele não aparece no ranking: ter avaliações e nenhuma relevante
    é evidência contrária, diferente de não ter descrição cadastrada.
    """
    weights = weights or CORPUS_WEIGHTS
    places: dict[str, dict] = {}

    def entry_for(place_id: str) -> dict:
        return places.setdefault(
            place_id,
            {"place_id": place_id, "score": 0.0, "coverage": 0.0, "mechanisms": {}},
        )

    for corpus, result in results.items():
        if result.get("skipped"):
            continue

        weight = weights[corpus]

        for place_id in result["place_ids_available"]:
            entry_for(place_id)["coverage"] += weight

        for place in result["places"]:
            entry = entry_for(place["place_id"])
            entry["score"] += weight / (k + place["position"])
            entry["mechanisms"][corpus] = place

    ranked = []

    for place in places.values():
        if not place["mechanisms"]:
            # tinha dado, mas nenhum documento relevante: não é candidato a recomendação
            continue

        coverage = place["coverage"]
        place["score"] = place["score"] / coverage if coverage else 0.0
        ranked.append(place)

    ranked.sort(key=lambda place: place["score"], reverse=True)

    for position, place in enumerate(ranked, start=1):
        place["position"] = position

    return ranked


def rerank(
    candidates: list[dict],
    names: dict[str, str],
) -> list[dict]:
    """Normaliza a relevância da fusão em 0–1 e anexa o nome do estabelecimento.

    Min-max (não divisão pelo topo): os scores do RRF ficam comprimidos numa
    faixa estreita, e só esticando até 0–1 a relevância pesa o mesmo que os
    critérios binários (horário, dieta) na combinação seguinte.
    """
    scores = [candidate["score"] for candidate in candidates]
    lowest = min(scores, default=0.0)
    highest = max(scores, default=0.0)
    span = highest - lowest

    def normalized(score: float) -> float:
        if span:
            return (score - lowest) / span
        return 1.0 if score > 0 else 0.0

    ranked = [
        {
            **candidate,
            "name": names.get(candidate["place_id"]),
            "score": normalized(candidate["score"]),
        }
        for candidate in candidates
    ]

    ranked.sort(key=lambda candidate: candidate["score"], reverse=True)

    for position, candidate in enumerate(ranked, start=1):
        candidate["position"] = position

    return ranked


def _coordinates(value: dict | None) -> tuple[float, float] | None:
    if not value:
        return None

    try:
        if "coordinates" in value:  # Point do banco: [latitude, longitude]
            latitude, longitude = value["coordinates"]
            return float(latitude), float(longitude)
        return float(value["latitude"]), float(value["longitude"])
    except (KeyError, TypeError, ValueError):
        return None


def _distance_km(first: tuple[float, float], second: tuple[float, float]) -> float:
    latitude_1, longitude_1 = map(radians, first)
    latitude_2, longitude_2 = map(radians, second)
    delta_latitude = latitude_2 - latitude_1
    delta_longitude = longitude_2 - longitude_1
    value = (
        sin(delta_latitude / 2) ** 2
        + cos(latitude_1) * cos(latitude_2) * sin(delta_longitude / 2) ** 2
    )
    return 6371 * 2 * asin(sqrt(value))


def _distance_criterion(
    place_id: str,
    distances: dict[str, float],
    max_distance: float,
) -> float | None:
    if place_id not in distances:
        return None
    if not max_distance:
        return 1.0
    return 1 - distances[place_id] / max_distance


def _rating_criterion(place: dict) -> float | None:
    rating = place.get("rating")
    if rating is None:
        return None
    return min(max(float(rating) / 5, 0.0), 1.0)


def prioritize(
    candidates: list[dict],
    priorities: dict[str, int],
    metadata: dict[str, dict],
    dietary_suitability: dict[str, float] | None = None,
    meal_categories: list[MealCategory] | None = None,
    time: str | None = None,
    location: dict | None = None,
) -> list[dict]:
    """Combina relevância (2/3) com as prioridades do usuário (1/3).

    A consulta é a base da recomendação; as prioridades ajustam o desempate.
    """
    user_location = _coordinates(location)
    distances = {}

    if user_location:
        for candidate in candidates:
            place = metadata.get(candidate["place_id"], {})
            coordinates = _coordinates(place.get("coordinates"))
            if coordinates:
                distances[candidate["place_id"]] = _distance_km(
                    user_location, coordinates
                )

    max_distance = max(distances.values(), default=0.0)
    hour = parse_hour(time) if time else None
    ranked = []

    for candidate in candidates:
        place_id = candidate["place_id"]
        place = metadata.get(place_id, {})
        criteria = {
            "relevance": candidate["score"],
            "dietary_suitability": (dietary_suitability or {}).get(place_id),
            "distance": _distance_criterion(place_id, distances, max_distance),
            "rating": _rating_criterion(place),
            "meal_time": meal_time_score(
                place.get("meal_categories"), meal_categories, hour
            ),
        }
        # Relevância = 2/3 do score; as prioridades dividem o 1/3 restante.
        # Sem isso a busca fica refém de rating/horário, que não mudam com o termo.
        weights = {
            "relevance": 2 * sum(priorities.values()) or 1,
            **priorities,
        }
        available = [
            criterion
            for criterion, value in criteria.items()
            if value is not None and weights.get(criterion, 0) > 0
        ]
        total_weight = sum(weights[criterion] for criterion in available)
        score = (
            sum(weights[criterion] * criteria[criterion] for criterion in available)
            / total_weight
            if total_weight
            else 0.0
        )
        ranked.append({
            **candidate,
            "score": score,
            "criteria": criteria,
            "distance_km": distances.get(place_id),
        })

    ranked.sort(key=lambda candidate: candidate["score"], reverse=True)

    for position, candidate in enumerate(ranked, start=1):
        candidate["position"] = position

    return ranked

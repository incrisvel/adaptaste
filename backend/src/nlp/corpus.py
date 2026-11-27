from collections import defaultdict
from typing import Any

from core.db.mongo import db

PROJECTION = {
    "_id": 0,
    "id": 1,
    "place_id": 1,
    "text_raw": 1,
    "text_nostopwords": 1,
    "text_lemmatized": 1,
}

DESCRIPTION_FIELDS = (
    "google_maps_description",
    "tripadvisor_description",
    "gemini_summary",
)

PLACE_PROJECTION = {
    "_id": 0,
    "id": 1,
    "name": 1,
    "description_lemmatized": 1,
    **{field: 1 for field in DESCRIPTION_FIELDS},
}


async def fetch_reviews(limit: int | None = None) -> list[dict[str, Any]]:
    """Reviews com texto, na ordem estável de _id — base da linha i dos artefatos."""
    cursor = db.reviews.find({"text_raw": {"$ne": None}}, PROJECTION).sort("_id", 1)

    if limit is not None:
        cursor = cursor.limit(limit)

    return await cursor.to_list(None)


def description_text(place: dict[str, Any]) -> str:
    """Une as fontes de descrição que existirem, sempre na mesma ordem."""
    return "\n".join(
        place[field].strip()
        for field in DESCRIPTION_FIELDS
        if (place.get(field) or "").strip()
    )


async def fetch_places() -> list[dict[str, Any]]:
    """Lugares com descrição, na ordem de _id — base da linha i dos artefatos de descrição."""
    query = {"$or": [{field: {"$ne": None}} for field in DESCRIPTION_FIELDS]}
    cursor = db.places.find(query, PLACE_PROJECTION).sort("_id", 1)
    places = await cursor.to_list(None)

    return [place for place in places if description_text(place)]


async def place_names(place_ids: list[str]) -> dict[str, str]:
    if not place_ids:
        return {}

    cursor = db.places.find(
        {"id": {"$in": place_ids}},
        {"_id": 0, "id": 1, "name": 1},
    )
    return {place["id"]: place.get("name") for place in await cursor.to_list(None)}


async def place_metadata(place_ids: list[str]) -> dict[str, dict]:
    if not place_ids:
        return {}

    cursor = db.places.find(
        {"id": {"$in": place_ids}},
        {
            "_id": 0,
            "id": 1,
            "rating": 1,
            "coordinates": 1,
            "image_url": 1,
            "address": 1,
            "google_maps_url": 1,
            "meal_categories": 1,
            "opening_hours": 1,
        },
    )
    return {place["id"]: place for place in await cursor.to_list(None)}


async def list_eating_conditions() -> list[dict[str, Any]]:
    """Condições disponíveis para o perfil alimentar."""
    cursor = db.eating_conditions.find(
        {},
        {"_id": 0, "id": 1, "name": 1},
    ).sort("name", 1)
    return await cursor.to_list(None)


async def top_rated_candidates(limit: int) -> list[dict]:
    """Candidatos iniciais quando ainda não há consulta ou perfil textual."""
    cursor = db.places.find(
        {"rating": {"$ne": None}},
        {"_id": 0, "id": 1},
    ).sort("rating", -1).limit(limit)
    return [
        {
            "place_id": place["id"],
            "score": 1.0,
            "coverage": 1.0,
            "mechanisms": {},
        }
        for place in await cursor.to_list(None)
    ]


async def fetch_eating_conditions(
    condition_ids: list[str],
) -> dict[str, list[str]]:
    """Termos relacionados às condições alimentares do usuário."""
    if not condition_ids:
        return {}

    cursor = db.eating_conditions.find(
        {"id": {"$in": condition_ids}},
        {"_id": 0, "id": 1, "related_terms": 1},
    )
    return {
        condition["id"]: condition.get("related_terms") or []
        for condition in await cursor.to_list(None)
    }


async def document_texts(
    place_ids: list[str],
    review_ids: list[str],
) -> dict[str, str]:
    """Texto dos documentos recuperados, agrupado por estabelecimento.

    Descrições vêm do próprio lugar; reviews vêm apenas dos documentos que
    entraram no ranking. É a base do cálculo de adequação alimentar em runtime.
    """
    texts: dict[str, list[str]] = defaultdict(list)

    if place_ids:
        cursor = db.places.find(
            {"id": {"$in": place_ids}},
            {"_id": 0, "id": 1, **{field: 1 for field in DESCRIPTION_FIELDS}},
        )
        for place in await cursor.to_list(None):
            text = description_text(place)
            if text:
                texts[place["id"]].append(text)

    if review_ids:
        cursor = db.reviews.find(
            {"id": {"$in": review_ids}},
            {"_id": 0, "place_id": 1, "text_raw": 1},
        )
        for review in await cursor.to_list(None):
            text = review.get("text_raw")
            if text:
                texts[review["place_id"]].append(text)

    return {
        place_id: " ".join(parts)
        for place_id, parts in texts.items()
        if parts
    }

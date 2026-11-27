from fastapi import APIRouter, Query

from application import repository
from application.dto import RecommendationRequest
from domain.models.schedule import TIME_PATTERN, WEEKDAY_DESCRIPTION, Weekday
from nlp.corpus import list_eating_conditions as list_condition_options
from recommendation import engine

router = APIRouter()


def _eating_conditions(value: str | None) -> list[str] | None:
    if not value:
        return None

    conditions = [
        condition.strip()
        for condition in value.split(",")
        if condition.strip()
    ]
    return list(dict.fromkeys(conditions)) or None


@router.get("/reviews")
async def list_reviews(limit: int = Query(5, ge=1, le=50), place_id: str | None = None):
    return await repository.list_reviews(limit, place_id)


@router.get("/eating-conditions")
async def list_eating_conditions():
    return await list_condition_options()


@router.get("/recommendations")
async def list_recommendations(
    q: str,
    k: int = Query(10, ge=1, le=50),
    dietary_suitability: int = Query(1, ge=1, le=5),
    distance: int = Query(1, ge=1, le=5),
    rating: int = Query(1, ge=1, le=5),
    meal_time: int = Query(1, ge=1, le=5),
    latitude: float | None = None,
    longitude: float | None = None,
    eating_conditions: str | None = None,
    preferences_text: str | None = None,
    day_of_week: Weekday | None = Query(
        None, description=WEEKDAY_DESCRIPTION
    ),
    time: str | None = Query(
        None, pattern=TIME_PATTERN, description="Horário no formato HH:MM"
    ),
):
    location = (
        {"latitude": latitude, "longitude": longitude}
        if latitude is not None and longitude is not None
        else None
    )
    return await engine.recommend(
        q,
        k,
        priorities={
            "dietary_suitability": dietary_suitability,
            "distance": distance,
            "rating": rating,
            "meal_time": meal_time,
        },
        location=location,
        eating_conditions=_eating_conditions(eating_conditions),
        preferences_text=preferences_text,
        meal_categories=None,
        day_of_week=day_of_week,
        time=time,
    )


@router.post("/recommendations")
async def create_recommendations(
    request: RecommendationRequest,
    k: int = Query(10, ge=1, le=50),
    q: str = Query("", description="Busca textual"),
):
    query = " ".join(
        part
        for part in (
            q,
            request.profile.eating_summary,
            request.search.preferences_text,
            " ".join(request.search.meal_categories),
        )
        if part
    )
    return await engine.recommend(
        query,
        k,
        priorities=request.priorities.model_dump(),
        location=request.location.model_dump() if request.location else None,
        eating_conditions=request.profile.eating_conditions,
        preferences_text=request.search.preferences_text,
        meal_categories=request.search.meal_categories,
        day_of_week=request.day_of_week,
        time=request.time,
    )

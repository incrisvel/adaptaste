from pydantic import BaseModel, Field

from domain.models.coordinates import Coordinates
from domain.models.schedule import (
    MEAL_CATEGORY_DESCRIPTION,
    TIME_PATTERN,
    WEEKDAY_DESCRIPTION,
    MealCategory,
    Weekday,
)


class EatingProfile(BaseModel):
    eating_conditions: list[str] = Field(default_factory=list)
    eating_summary: str | None = None


class PlaceSearch(BaseModel):
    preferences_text: str = ""
    meal_categories: list[MealCategory] = Field(
        default_factory=list, description=MEAL_CATEGORY_DESCRIPTION
    )


class RecommendationPriorities(BaseModel):
    distance: int = Field(1, ge=1, le=5)
    dietary_suitability: int = Field(1, ge=1, le=5)
    rating: int = Field(1, ge=1, le=5)
    meal_time: int = Field(1, ge=1, le=5)


class RecommendationRequest(BaseModel):
    profile: EatingProfile
    search: PlaceSearch
    priorities: RecommendationPriorities
    location: Coordinates | None = None
    day_of_week: Weekday | None = Field(None, description=WEEKDAY_DESCRIPTION)
    time: str | None = Field(
        None, pattern=TIME_PATTERN, description="Horário no formato HH:MM"
    )

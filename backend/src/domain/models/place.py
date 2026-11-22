from pydantic import BaseModel

from domain.models.coordinates import GeoPoint
from domain.models.schedule import MealCategory, Weekday


class Place(BaseModel):
    id: str
    name: str
    rating: float
    address: str
    google_maps_url: str
    google_maps_description: str | None = None
    gemini_summary: str | None = None
    tripadvisor_description: str | None = None
    image_url: str
    coordinates: GeoPoint
    opening_hours: dict[Weekday, list[str] | str]
    meal_categories: list[MealCategory]

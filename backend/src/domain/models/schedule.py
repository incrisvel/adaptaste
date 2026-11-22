from datetime import datetime
from typing import Literal

Weekday = Literal[
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
]

WEEKDAYS: tuple[Weekday, ...] = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)

MealCategory = Literal["breakfast", "lunch", "snack", "dinner"]

MEAL_CATEGORIES: tuple[MealCategory, ...] = (
    "breakfast",
    "lunch",
    "snack",
    "dinner",
)

WEEKDAY_DESCRIPTION = "monday, tuesday, ..., sunday"
MEAL_CATEGORY_DESCRIPTION = "breakfast, lunch, snack, dinner"
TIME_PATTERN = r"^([01]?\d|2[0-3]):[0-5]\d$"


def today_weekday(now: datetime | None = None) -> Weekday:
    return WEEKDAYS[(now or datetime.now()).weekday()]

from datetime import datetime

from domain.models.schedule import MealCategory


def parse_hour(time: str | None, now: datetime | None = None) -> int:
    if time:
        try:
            return int(time.split(":", 1)[0])
        except (TypeError, ValueError):
            pass

    return (now or datetime.now()).hour


def categories_for_hour(hour: int) -> list[MealCategory]:
    if 5 <= hour < 11:
        return ["breakfast"]
    if 11 <= hour < 15:
        return ["lunch"]
    if 15 <= hour < 18:
        return ["snack"]
    return ["dinner"]


def _category(value: str) -> str:
    return value.strip().casefold()


def meal_time_score(
    place_categories: list[str] | None,
    requested_categories: list[MealCategory] | None,
    hour: int | None,
) -> float | None:
    """Adequação ao horário ou às categorias de refeição pedidas pelo usuário.

    Quando o usuário informa categorias, elas substituem o horário por completo.
    Sem categorias informadas, o horário informado define a preferência, que é
    um sinal mais fraco. Sem horário, o critério não existe: o relógio do
    servidor não deve decidir a busca.
    """
    if not place_categories:
        return None

    if not requested_categories and hour is None:
        return None

    preferred = (
        {_category(category) for category in requested_categories}
        if requested_categories
        else set(categories_for_hour(hour))
    )
    preferred.discard("")

    if not preferred:
        return None

    offered = {_category(category) for category in place_categories}
    return len(preferred & offered) / len(preferred)

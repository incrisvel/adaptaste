import pytest

from recommendation.meal_time import (
    categories_for_hour,
    meal_time_score,
    parse_hour,
)


def test_categorias_por_horario():
    assert categories_for_hour(8) == ["breakfast"]
    assert categories_for_hour(12) == ["lunch"]
    assert categories_for_hour(16) == ["snack"]
    assert categories_for_hour(20) == ["dinner"]


def test_parse_hour_aceita_hh_mm():
    assert parse_hour("18:30") == 18


def test_meal_time_usa_horario_quando_nao_ha_categorias():
    assert meal_time_score(["lunch", "dinner"], None, 12) == pytest.approx(1.0)


def test_meal_time_categorias_informadas_substituem_horario():
    assert meal_time_score(["dinner"], ["dinner"], 8) == pytest.approx(1.0)
    assert meal_time_score(["breakfast"], ["dinner"], 8) == pytest.approx(0.0)


def test_meal_time_sem_categorias_do_lugar_e_indisponivel():
    assert meal_time_score([], ["dinner"], 20) is None


def test_meal_time_sem_horario_e_sem_categorias_e_indisponivel():
    assert meal_time_score(["lunch"], None, None) is None

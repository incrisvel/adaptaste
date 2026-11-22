import pytest

from recommendation.dietary import dietary_suitability, normalize

CONDITIONS = {
    "vegan": ["vegano", "vegana"],
    "celiac": ["sem glúten"],
}


def test_normalize_remove_acentos_e_caixa():
    assert normalize("  Opção VEGANA  ") == "opcao vegana"


def test_dietary_suitability_conta_condicoes_atendidas():
    scores = dietary_suitability(
        {
            "p1": "Temos pratos veganos e opções sem glúten.",
            "p2": "Churrascaria tradicional.",
        },
        CONDITIONS,
        preferences_text=None,
    )

    assert scores["p1"] == pytest.approx(1.0)
    assert scores["p2"] == pytest.approx(0.0)


def test_dietary_suitability_usa_preferencias_como_cobertura():
    scores = dietary_suitability(
        {"p1": "Comida caseira e saudável."},
        conditions=None,
        preferences_text="comida caseira e apimentada",
    )

    assert scores["p1"] == pytest.approx(1 / 2)


def test_dietary_suitability_ignora_condicao_sem_termos():
    scores = dietary_suitability(
        {"p1": "Temos pratos veganos."},
        {"vegan": ["vegano"], "empty": []},
        preferences_text=None,
    )

    assert scores["p1"] == pytest.approx(1.0)


def test_dietary_suitability_sem_perfil_nao_pontua():
    assert dietary_suitability({"p1": "comida"}, None, None) == {}

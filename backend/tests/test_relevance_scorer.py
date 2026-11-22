import pytest

from recommendation.relevance_scorer import (
    description_place_ranking,
    place_rankings,
    review_place_ranking,
)


def test_description_place_ranking_usa_um_documento_por_estabelecimento():
    documents = [
        {"place_id": "p1", "position": 1, "score": 0.9},
        {"place_id": "p2", "position": 2, "score": 0.7},
    ]

    places = description_place_ranking(documents)

    assert [place["place_id"] for place in places] == ["p1", "p2"]
    assert [place["position"] for place in places] == [1, 2]
    assert places[0]["score"] == pytest.approx(0.9)
    assert places[0]["documents"][0]["place_id"] == "p1"


def test_review_place_ranking_soma_as_tres_melhores_reviews():
    documents = [
        {"place_id": "p1", "position": 1, "score": 0.9},
        {"place_id": "p2", "position": 2, "score": 0.8},
        {"place_id": "p2", "position": 3, "score": 0.7},
        {"place_id": "p2", "position": 4, "score": 0.6},
    ]

    places = review_place_ranking(documents)

    assert [place["place_id"] for place in places] == ["p2", "p1"]
    assert places[0]["score"] == pytest.approx(0.8 + 0.7 + 0.6)
    assert places[1]["score"] == pytest.approx(0.9)


def test_review_place_ranking_ignora_a_quarta_review():
    documents = [
        {"place_id": "p1", "position": position, "score": 0.5}
        for position in (1, 2, 3, 4)
    ]

    places = review_place_ranking(documents)

    assert places[0]["score"] == pytest.approx(1.5)
    assert len(places[0]["documents"]) == 3


def test_place_rankings_separa_descricao_e_review():
    retrievals = {
        "description": {
            "documents": [{"place_id": "p1", "position": 1, "score": 0.9}],
            "place_ids_available": {"p1"},
            "skipped": None,
        },
        "review": {
            "documents": [{"place_id": "p1", "position": 1, "score": 0.8}],
            "place_ids_available": {"p1"},
            "skipped": None,
        },
    }

    rankings = place_rankings(retrievals)

    assert rankings["description"]["places"][0]["score"] == pytest.approx(0.9)
    assert rankings["review"]["places"][0]["score"] == pytest.approx(0.8)

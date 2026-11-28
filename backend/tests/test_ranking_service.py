import pytest

from recommendation.ranking_service import fuse, prioritize, rerank


def response(places, available, skipped=None):
    return {
        "places": [
            {"place_id": place_id, "position": position, "score": 0.0, "documents": []}
            for place_id, position in places
        ],
        "place_ids_available": set(available),
        "skipped": skipped,
    }


def test_fuse_normaliza_por_cobertura_de_dados():
    so_reviews = {
        "review": response([("p", 1)], {"p"}),
    }
    com_descricao_sem_aparecer = {
        "description": response([], {"p"}),
        "review": response([("p", 1)], {"p"}),
    }

    assert fuse(so_reviews)[0]["score"] > fuse(com_descricao_sem_aparecer)[0]["score"]


def test_fuse_ignora_corpus_skipped():
    normal = {
        "review": response([("p", 1)], {"p"}),
        "description": response([], {"p"}),
    }
    skipped = {
        "review": response([("p", 1)], {"p"}),
        "description": response([], {"p"}, skipped="consulta sem termos"),
    }

    assert fuse(skipped)[0]["score"] == pytest.approx(2 * fuse(normal)[0]["score"])


def test_fuse_nao_repete_estabelecimento_e_numera_posicoes():
    results = {
        "review": response([("p1", 1), ("p2", 2)], {"p1", "p2"}),
        "description": response([("p2", 1), ("p1", 3)], {"p1", "p2"}),
    }

    fused = fuse(results)

    assert len({place["place_id"] for place in fused}) == 2
    assert [place["position"] for place in fused] == [1, 2]


def test_fuse_nao_devolve_lugar_fora_de_todos_os_rankings():
    results = {
        "review": response([("p1", 1)], {"p1", "p2"}),
        "description": response([("p1", 1)], {"p1", "p2"}),
    }

    assert [place["place_id"] for place in fuse(results)] == ["p1"]


def test_fuse_guarda_o_resultado_de_cada_corpus():
    results = {"review": response([("p", 1)], {"p"})}

    fused = fuse(results)

    assert set(fused[0]["mechanisms"]) == {"review"}
    assert fused[0]["mechanisms"]["review"]["position"] == 1


def test_rerank_normaliza_a_relevancia_entre_os_candidatos():
    candidates = [
        {"place_id": "p1", "score": 0.5, "mechanisms": {}},
        {"place_id": "p2", "score": 0.25, "mechanisms": {}},
    ]

    ranked = rerank(candidates, names={"p1": "A"})

    assert ranked[0]["place_id"] == "p1"
    assert ranked[0]["score"] == pytest.approx(1.0)
    assert ranked[1]["score"] == pytest.approx(0.0)
    assert ranked[0]["name"] == "A"


def test_rerank_mantem_relevancia_quando_todos_os_scores_sao_iguais():
    candidates = [
        {"place_id": "p1", "score": 1.0, "mechanisms": {}},
        {"place_id": "p2", "score": 1.0, "mechanisms": {}},
    ]

    ranked = rerank(candidates, names={})

    assert [candidate["score"] for candidate in ranked] == [1.0, 1.0]


def test_prioritize_relevancia_vence_prioridades_quando_prioridades_iguais():
    candidates = [
        {"place_id": "p1", "score": 1.0, "name": "A"},
        {"place_id": "p2", "score": 0.0, "name": "B"},
    ]
    priorities = {
        "dietary_suitability": 3,
        "distance": 3,
        "rating": 3,
        "meal_time": 3,
    }
    metadata = {"p1": {"rating": 3.0}, "p2": {"rating": 5.0}}

    ranked = prioritize(candidates, priorities, metadata)

    assert ranked[0]["place_id"] == "p1"


def test_prioritize_aplica_pesos_sem_zerar_os_outros_criterios():
    candidates = [
        {"place_id": "p1", "score": 1.0, "name": "A"},
        {"place_id": "p2", "score": 0.8, "name": "B"},
    ]
    priorities = {
        "dietary_suitability": 4,
        "distance": 4,
        "rating": 2,
        "meal_time": 1,
    }
    metadata = {
        "p1": {"rating": 4.0, "coordinates": {"latitude": -26.9, "longitude": -49.0}},
        "p2": {"rating": 5.0, "coordinates": {"latitude": -26.91, "longitude": -49.01}},
    }

    ranked = prioritize(
        candidates,
        priorities,
        metadata,
        dietary_suitability={"p1": 1.0, "p2": 0.0},
        location={"latitude": -26.9, "longitude": -49.0},
    )

    assert ranked[0]["place_id"] == "p1"
    assert ranked[0]["criteria"]["distance"] == pytest.approx(1.0)
    assert ranked[0]["criteria"]["rating"] == pytest.approx(0.8)
    assert ranked[0]["criteria"]["dietary_suitability"] == 1.0
    assert ranked[0]["distance_km"] == pytest.approx(0.0)
    assert ranked[0]["score"] < 1.0
    assert ranked[0]["score"] > ranked[1]["score"]


def test_prioritize_le_coordenadas_geojson():
    candidates = [{"place_id": "p1", "score": 1.0, "name": "A"}]
    metadata = {
        "p1": {
            "rating": 4.0,
            "coordinates": {"type": "Point", "coordinates": [-26.9, -49.0]},
        }
    }

    ranked = prioritize(
        candidates,
        {"distance": 1},
        metadata,
        location={"latitude": -26.9, "longitude": -49.0},
    )

    assert ranked[0]["criteria"]["distance"] == pytest.approx(1.0)


def test_prioritize_ignora_criterio_sem_dados():
    candidates = [{"place_id": "p1", "score": 0.5, "name": "A"}]

    ranked = prioritize(
        candidates,
        {"dietary_suitability": 1, "distance": 1, "rating": 1, "meal_time": 1},
        metadata={},
        location=None,
    )

    assert ranked[0]["criteria"]["distance"] is None
    assert ranked[0]["criteria"]["meal_time"] is None
    assert ranked[0]["criteria"]["dietary_suitability"] is None
    assert ranked[0]["distance_km"] is None
    assert ranked[0]["score"] == pytest.approx(0.5)


def test_prioritize_meal_time_usa_horario_sem_categorias():
    candidates = [{"place_id": "p1", "score": 1.0, "name": "A"}]
    metadata = {"p1": {"meal_categories": ["lunch", "dinner"]}}

    ranked = prioritize(
        candidates,
        {"meal_time": 5},
        metadata,
        time="12:30",
    )

    assert ranked[0]["criteria"]["meal_time"] == pytest.approx(1.0)


def test_prioritize_meal_time_prioriza_categorias_informadas():
    candidates = [
        {"place_id": "p1", "score": 1.0, "name": "A"},
        {"place_id": "p2", "score": 1.0, "name": "B"},
    ]
    metadata = {
        "p1": {"meal_categories": ["breakfast"]},
        "p2": {"meal_categories": ["dinner"]},
    }

    ranked = prioritize(
        candidates,
        {"meal_time": 5},
        metadata,
        meal_categories=["dinner"],
        time="08:00",
    )

    assert ranked[0]["place_id"] == "p2"
    assert ranked[0]["criteria"]["meal_time"] == pytest.approx(1.0)
    assert ranked[1]["criteria"]["meal_time"] == pytest.approx(0.0)

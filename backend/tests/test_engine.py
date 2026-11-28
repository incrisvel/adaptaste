import asyncio
from collections import Counter

from application.dto import (
    EatingProfile,
    PlaceSearch,
    RecommendationPriorities,
    RecommendationRequest,
)
from application.router import (
    create_recommendations,
    list_eating_conditions,
    list_recommendations,
)
from recommendation import candidate_retriever, engine


def fake_retrieve_all(encoded):
    return {
        "description": {
            "corpus": "description",
            "documents": [
                {"doc_id": "p1", "place_id": "p1", "position": 1, "score": 0.9},
            ],
            "place_ids_available": {"p1", "p2", "p3"},
            "skipped": None,
        },
        "review": {
            "corpus": "review",
            "documents": [
                {"doc_id": "r1", "place_id": "p1", "position": 1, "score": 0.8},
                {"doc_id": "r2", "place_id": "p2", "position": 2, "score": 0.7},
                {"doc_id": "r3", "place_id": "p1", "position": 3, "score": 0.6},
            ],
            "place_ids_available": {"p1", "p2", "p3"},
            "skipped": None,
        },
    }


def prepare(monkeypatch):
    monkeypatch.setattr(
        candidate_retriever,
        "encode_query",
        lambda query: {"raw": query, "lemmatized": ["x"], "bert": None},
    )
    monkeypatch.setattr(candidate_retriever, "retrieve_all", fake_retrieve_all)
    monkeypatch.setattr(engine, "place_names", lambda ids: _async({"p1": "A"}))
    monkeypatch.setattr(engine, "place_metadata", lambda ids: _async({}))
    monkeypatch.setattr(engine, "document_texts", lambda places, reviews: _async({}))
    monkeypatch.setattr(
        engine, "fetch_eating_conditions", lambda ids: _async({})
    )
    monkeypatch.setattr(
        engine,
        "top_rated_candidates",
        lambda limit: _async([
            {
                "place_id": "p1",
                "score": 1.0,
                "coverage": 1.0,
                "mechanisms": {},
            }
        ]),
    )
    monkeypatch.setattr(engine, "_reviews_indexed", lambda: Counter({"p1": 1, "p2": 2}))


async def _async(value):
    return value


def test_recommend_devolve_no_maximo_k(monkeypatch):
    prepare(monkeypatch)

    result = asyncio.run(engine.recommend("q", k=1))

    assert len(result) == 1


def test_recommend_devolve_uma_linha_por_estabelecimento(monkeypatch):
    prepare(monkeypatch)

    result = asyncio.run(engine.recommend("q", k=10))

    assert [candidate["place_id"] for candidate in result] == ["p1", "p2"]
    assert [candidate["position"] for candidate in result] == [1, 2]


def test_recommend_traz_as_evidencias(monkeypatch):
    prepare(monkeypatch)

    result = asyncio.run(engine.recommend("q", k=1))

    assert result[0]["name"] == "A"
    assert result[0]["reviews_indexed"] == 1
    assert result[0]["criteria"]["relevance"] == 1.0
    assert set(result[0]["mechanisms"]) == {"description", "review"}


def test_recommend_descarta_estabelecimento_fechado(monkeypatch):
    prepare(monkeypatch)

    async def metadata(ids):
        return {
            "p1": {
                "opening_hours": {"monday": ["18:00", "23:00"]},
            }
        }

    monkeypatch.setattr(engine, "place_metadata", metadata)

    result = asyncio.run(
        engine.recommend("q", k=10, day_of_week="monday", time="12:00")
    )

    assert [candidate["place_id"] for candidate in result] == ["p2"]


def test_recommend_sem_horario_nao_descarta_estabelecimento_fechado(monkeypatch):
    prepare(monkeypatch)
    monkeypatch.setattr(engine, "is_open", lambda *args, **kwargs: False)

    result = asyncio.run(engine.recommend("q", k=10))

    assert [candidate["place_id"] for candidate in result] == ["p1", "p2"]


def test_recommend_sem_horario_nao_usa_meal_time_do_relogio(monkeypatch):
    prepare(monkeypatch)

    async def metadata(ids):
        return {"p1": {"meal_categories": ["breakfast", "lunch", "dinner"]}}

    monkeypatch.setattr(engine, "place_metadata", metadata)

    result = asyncio.run(engine.recommend("q", k=1))

    assert result[0]["criteria"]["meal_time"] is None


def test_recommend_usa_dietary_runtime(monkeypatch):
    prepare(monkeypatch)

    async def texts(places, reviews):
        return {"p1": "opções veganas e sem glúten", "p2": "churrascaria"}

    async def conditions(ids):
        return {"vegan": ["vegano", "vegana"], "celiac": ["sem glúten"]}

    monkeypatch.setattr(engine, "document_texts", texts)
    monkeypatch.setattr(engine, "fetch_eating_conditions", conditions)

    result = asyncio.run(
        engine.recommend(
            "q",
            k=10,
            eating_conditions=["vegan", "celiac"],
            priorities={
                "dietary_suitability": 5,
                "distance": 1,
                "rating": 1,
                "meal_time": 1,
            },
        )
    )

    assert result[0]["place_id"] == "p1"
    assert result[0]["criteria"]["dietary_suitability"] == 1.0
    assert result[1]["criteria"]["dietary_suitability"] == 0.0


def test_recommend_sem_consulta_usa_candidatos_iniciais(monkeypatch):
    prepare(monkeypatch)

    async def initial(limit):
        return [
            {
                "place_id": "p2",
                "score": 1.0,
                "coverage": 1.0,
                "mechanisms": {},
            },
            {
                "place_id": "p1",
                "score": 1.0,
                "coverage": 1.0,
                "mechanisms": {},
            },
        ]

    monkeypatch.setattr(engine, "top_rated_candidates", initial)

    result = asyncio.run(engine.recommend("", k=10))

    assert [candidate["place_id"] for candidate in result] == ["p2", "p1"]
    assert all(candidate["criteria"]["relevance"] == 1.0 for candidate in result)


def test_recommend_usa_preferences_como_busca_quando_q_vazio(monkeypatch):
    prepare(monkeypatch)
    captured = {}

    def encode(query):
        captured["query"] = query
        return {"raw": query, "lemmatized": ["x"], "bert": None}

    monkeypatch.setattr(candidate_retriever, "encode_query", encode)

    asyncio.run(engine.recommend("", k=1, preferences_text="vegano"))

    assert captured["query"] == "vegano"


def test_recommend_anexa_metadados_do_estabelecimento(monkeypatch):
    prepare(monkeypatch)

    async def metadata(ids):
        return {
            "p1": {
                "rating": 4.5,
                "image_url": "https://example.com/p1.jpg",
                "address": "Rua A",
                "coordinates": {"type": "Point", "coordinates": [-26.9, -49.0]},
                "meal_categories": ["lunch"],
            }
        }

    monkeypatch.setattr(engine, "place_metadata", metadata)

    result = asyncio.run(engine.recommend("q", k=1))

    assert result[0]["rating"] == 4.5
    assert result[0]["image_url"] == "https://example.com/p1.jpg"
    assert result[0]["address"] == "Rua A"
    assert result[0]["meal_categories"] == ["lunch"]


def test_list_eating_conditions_delega_para_o_corpus(monkeypatch):
    async def options():
        return [{"id": "vegan", "name": "Veganismo"}]

    monkeypatch.setattr("application.router.list_condition_options", options)

    assert asyncio.run(list_eating_conditions()) == [
        {"id": "vegan", "name": "Veganismo"}
    ]


def test_create_recommendations_inclui_q_na_busca(monkeypatch):
    captured = {}

    async def fake_recommend(query, k, **kwargs):
        captured.update(query=query, k=k, **kwargs)
        return []

    monkeypatch.setattr("application.router.engine.recommend", fake_recommend)
    request = RecommendationRequest(
        profile=EatingProfile(eating_summary="resumo"),
        search=PlaceSearch(preferences_text="preferencias", meal_categories=["lunch"]),
        priorities=RecommendationPriorities(),
    )

    asyncio.run(create_recommendations(request, k=5, q="vegano"))

    assert captured["query"] == "vegano resumo preferencias lunch"
    assert captured["k"] == 5
    assert captured["meal_categories"] == ["lunch"]


def test_get_recommendations_encaminha_prioridades_localizacao_e_perfil(monkeypatch):
    captured = {}

    async def fake_recommend(
        query,
        k,
        priorities=None,
        location=None,
        eating_conditions=None,
        preferences_text=None,
        meal_categories=None,
        day_of_week=None,
        time=None,
    ):
        captured.update(
            query=query,
            k=k,
            priorities=priorities,
            location=location,
            eating_conditions=eating_conditions,
            preferences_text=preferences_text,
            meal_categories=meal_categories,
            day_of_week=day_of_week,
            time=time,
        )
        return []

    monkeypatch.setattr("application.router.engine.recommend", fake_recommend)

    asyncio.run(
        list_recommendations(
            "vegano",
            5,
            dietary_suitability=4,
            distance=3,
            rating=2,
            meal_time=1,
            latitude=-26.9,
            longitude=-49.0,
            eating_conditions="vegan,celiac",
            day_of_week="wednesday",
            time="12:30",
        )
    )

    assert captured == {
        "query": "vegano",
        "k": 5,
        "priorities": {
            "dietary_suitability": 4,
            "distance": 3,
            "rating": 2,
            "meal_time": 1,
        },
        "location": {"latitude": -26.9, "longitude": -49.0},
        "eating_conditions": ["vegan", "celiac"],
        "preferences_text": None,
        "meal_categories": None,
        "day_of_week": "wednesday",
        "time": "12:30",
    }

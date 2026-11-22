import asyncio
from types import SimpleNamespace

from nlp import corpus
from nlp.corpus import description_text


def test_description_text_junta_na_ordem_dos_campos():
    place = {
        "gemini_summary": "resumo",
        "tripadvisor_description": "tripadvisor",
        "google_maps_description": "google",
    }

    assert description_text(place) == "google\ntripadvisor\nresumo"


def test_description_text_ignora_vazias():
    place = {
        "google_maps_description": "   ",
        "tripadvisor_description": None,
        "gemini_summary": "só o resumo",
    }

    assert description_text(place) == "só o resumo"


def test_description_text_sem_nenhuma_fonte_e_vazia():
    assert description_text({}) == ""


class FakeCursor:
    def __init__(self, documents):
        self.documents = documents

    async def to_list(self, length):
        return self.documents


class FakeCollection:
    def __init__(self, documents):
        self.documents = documents
        self.queries = []

    def find(self, query, projection=None):
        self.queries.append(query)
        return FakeCursor(self.documents)


def test_fetch_eating_conditions_consulta_pelo_id(monkeypatch):
    collection = FakeCollection([
        {"id": "vegan", "related_terms": ["vegano"]},
    ])
    monkeypatch.setattr(
        corpus, "db", SimpleNamespace(eating_conditions=collection)
    )

    result = asyncio.run(corpus.fetch_eating_conditions(["vegan"]))

    assert result == {"vegan": ["vegano"]}
    assert collection.queries == [{"id": {"$in": ["vegan"]}}]


def test_document_texts_busca_reviews_pelo_id(monkeypatch):
    places = FakeCollection([])
    reviews = FakeCollection([
        {"place_id": "p1", "text_raw": "texto da review"},
    ])
    monkeypatch.setattr(
        corpus, "db", SimpleNamespace(places=places, reviews=reviews)
    )

    texts = asyncio.run(corpus.document_texts([], ["r1"]))

    assert texts == {"p1": "texto da review"}
    assert reviews.queries == [{"id": {"$in": ["r1"]}}]

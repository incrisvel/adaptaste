import re
import unicodedata

CONDITION_WEIGHT = 0.7
PREFERENCES_WEIGHT = 0.3
MIN_PREFERENCE_TERM_LENGTH = 4

PREFERENCE_STOPWORDS = frozenset({
    "para", "pelo", "pela", "pelos", "pelas", "comer", "comida", "lugar",
    "restaurante", "opcao", "opcoes", "quero", "queria", "procuro", "algo",
    "onde", "perto", "muito", "pouco", "mais", "menos", "sem", "nao",
})


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text or "")
    without_accents = "".join(
        character for character in decomposed if not unicodedata.combining(character)
    )
    return re.sub(r"[^a-z0-9]+", " ", without_accents.casefold()).strip()


def _normalized_conditions(
    conditions: dict[str, list[str]] | None,
) -> dict[str, list[str]]:
    normalized = {}

    for condition_id, terms in (conditions or {}).items():
        values = [value for term in terms or [] if (value := normalize(term))]
        if values:
            normalized[condition_id] = values

    return normalized


def _preference_terms(preferences_text: str | None) -> list[str]:
    if not preferences_text:
        return []

    tokens = re.findall(r"\w+", normalize(preferences_text))
    return [
        token
        for token in dict.fromkeys(tokens)
        if len(token) >= MIN_PREFERENCE_TERM_LENGTH
        and token not in PREFERENCE_STOPWORDS
    ]


def _condition_score(text: str, terms_by_condition: dict[str, list[str]]) -> float | None:
    if not terms_by_condition:
        return None

    matched = sum(
        1
        for terms in terms_by_condition.values()
        if any(term in text for term in terms)
    )
    return matched / len(terms_by_condition)


def _preference_score(text: str, terms: list[str]) -> float | None:
    if not terms:
        return None

    matched = sum(1 for term in terms if term in text)
    return matched / len(terms)


def _weighted(parts: list[tuple[float | None, float]]) -> float | None:
    available = [(value, weight) for value, weight in parts if value is not None]

    if not available:
        return None

    total_weight = sum(weight for _, weight in available)
    return sum(value * weight for value, weight in available) / total_weight


def dietary_suitability(
    texts_by_place: dict[str, str],
    conditions: dict[str, list[str]] | None,
    preferences_text: str | None,
) -> dict[str, float]:
    """Percentual de adequação do estabelecimento ao perfil alimentar do usuário.

    Cada condição vale 1 quando ao menos um termo relacionado aparece nos
    documentos recuperados para o estabelecimento. O texto de preferências entra
    como cobertura dos termos que o usuário escreveu.
    """
    terms_by_condition = _normalized_conditions(conditions)
    preference_terms = _preference_terms(preferences_text)

    if not terms_by_condition and not preference_terms:
        return {}

    scores = {}

    for place_id, text in texts_by_place.items():
        normalized = normalize(text)
        score = _weighted([
            (_condition_score(normalized, terms_by_condition), CONDITION_WEIGHT),
            (_preference_score(normalized, preference_terms), PREFERENCES_WEIGHT),
        ])

        if score is not None:
            scores[place_id] = score

    return scores

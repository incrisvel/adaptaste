"""Roda cenários de busca na API e imprime as tabelas em Markdown.

Uso com os cenários prontos do relatório:

    cd backend
    uv run python scripts/search_scenarios.py --suite

Uso avulso:

    uv run python scripts/search_scenarios.py --query "café da manhã" --eating-conditions celiac
    uv run python scripts/search_scenarios.py --query hamburguer --lat -26.9196 --lon -49.0657 --distance 5
    uv run python scripts/search_scenarios.py --query "café da manhã" --meal-categories breakfast --day friday --time 08:00

A API precisa estar no ar (o padrão é http://localhost:8000).
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field

DEFAULT_API = os.environ.get("ADAPTASTE_API", "http://localhost:8000")
MAIN_QUERY = "café da manhã"
CENTRO = (-26.9196, -49.0657)  # Praça XV de Novembro
NORTE = (-26.8848, -49.0844)  # perto do Restaurante Krauss

DEFAULT_PRIORITIES = {
    "distance": 1,
    "dietary_suitability": 1,
    "rating": 1,
    "meal_time": 1,
}


@dataclass
class Scenario:
    label: str
    query: str
    params: dict = field(default_factory=dict)
    method: str = "GET"


def _post_body(
    eating_conditions: list[str] | None = None,
    meal_categories: list[str] | None = None,
    preferences_text: str = "",
    priorities: dict | None = None,
    location: dict | None = None,
    day: str | None = None,
    time: str | None = None,
) -> dict:
    return {
        "profile": {
            "eating_conditions": eating_conditions or [],
            "eating_summary": None,
        },
        "search": {
            "preferences_text": preferences_text,
            "meal_categories": meal_categories or [],
        },
        "priorities": priorities or dict(DEFAULT_PRIORITIES),
        "location": location,
        "day_of_week": day,
        "time": time,
    }


def suite() -> list[Scenario]:
    centro = {"latitude": CENTRO[0], "longitude": CENTRO[1], "distance": 5}
    norte = {"latitude": NORTE[0], "longitude": NORTE[1], "distance": 5}

    return [
        Scenario("Base", MAIN_QUERY),
        Scenario("Restrição celíaca", MAIN_QUERY, {"eating_conditions": "celiac"}),
        Scenario(
            "Restrição lactose",
            MAIN_QUERY,
            {"eating_conditions": "lactose_intolerance"},
        ),
        Scenario("Localização centro + distância 5", MAIN_QUERY, centro),
        Scenario("Localização norte + distância 5", MAIN_QUERY, norte),
        Scenario("Prioridade nota 5", MAIN_QUERY, {"rating": 5}),
        Scenario(
            "Prioridade adequação alimentar 5 (celíaco)",
            MAIN_QUERY,
            {"eating_conditions": "celiac", "dietary_suitability": 5},
        ),
        Scenario(
            "Horário: sexta 12:00",
            MAIN_QUERY,
            {"day_of_week": "friday", "time": "12:00"},
        ),
        Scenario(
            "Refeição café da manhã (POST, sexta 08:00)",
            MAIN_QUERY,
            _post_body(
                meal_categories=["breakfast"],
                day="friday",
                time="08:00",
            ),
            method="POST",
        ),
    ]


def contrast() -> list[Scenario]:
    combinado = {
        "eating_conditions": "celiac",
        "latitude": CENTRO[0],
        "longitude": CENTRO[1],
        "dietary_suitability": 5,
        "distance": 3,
    }

    return [
        Scenario("Base", "frutos do mar"),
        Scenario("Combinado (celíaco + centro + dieta 5 + distância 3)", "frutos do mar", combinado),
        Scenario("Base", "marmita"),
    ]


def fetch(api: str, scenario: Scenario, k: int) -> list[dict]:
    query = urllib.parse.urlencode({"q": scenario.query, "k": k})

    if scenario.method == "POST":
        request = urllib.request.Request(
            f"{api}/recommendations?{query}",
            data=json.dumps(scenario.params).encode(),
            headers={"Content-Type": "application/json"},
        )
    else:
        request = urllib.request.Request(
            f"{api}/recommendations?{urllib.parse.urlencode({'q': scenario.query, 'k': k, **scenario.params})}"
        )

    with urllib.request.urlopen(request, timeout=180) as response:
        return json.load(response)


def _fmt(value, digits: int = 3) -> str:
    return "—" if value is None else f"{value:.{digits}f}"


def _fmt_km(value) -> str:
    return "—" if value is None else f"{value:.1f} km"


def _table(results: list[dict]) -> list[str]:
    lines = [
        "| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |",
        "|---:|:---|---:|---:|---:|---:|---:|---:|",
    ]

    for place in results:
        criteria = place.get("criteria") or {}
        lines.append(
            "| {position} | {name} | {score} | {relevance} | {dietary} | "
            "{distance} | {rating} | {meal} |".format(
                position=place.get("position"),
                name=place.get("name") or "—",
                score=_fmt(place.get("score")),
                relevance=_fmt(criteria.get("relevance")),
                dietary=_fmt(criteria.get("dietary_suitability")),
                distance=_fmt_km(place.get("distance_km")),
                rating=_fmt(place.get("rating"), 1),
                meal=_fmt(criteria.get("meal_time"), 1),
            )
        )

    return lines


def _mean(values: list[float]) -> float | None:
    values = [value for value in values if value is not None]
    return sum(values) / len(values) if values else None


def _names(results: list[dict]) -> list[str]:
    return [place.get("name") or "—" for place in results]


def _divergence(results: list[dict], baseline: list[dict]) -> tuple[int, float]:
    current = {place["place_id"] for place in results}
    base = {place["place_id"] for place in baseline}
    union = current | base
    return len(current & base), len(current & base) / len(union) if union else 1.0


def _summary_row(label: str, results: list[dict], baseline: list[dict]) -> str:
    intersection, jaccard = _divergence(results, baseline)
    dietary = _mean([
        (place.get("criteria") or {}).get("dietary_suitability")
        for place in results
    ])
    distance = _mean([place.get("distance_km") for place in results])
    rating = _mean([place.get("rating") for place in results])

    return (
        f"| {label} | {_names(results)[0]} | {intersection}/3 | {jaccard:.2f} | "
        f"{_fmt(dietary)} | {_fmt_km(distance)} | {_fmt(rating, 1)} |"
    )


def _params_description(scenario: Scenario) -> str:
    if scenario.method == "POST":
        body = scenario.params
        parts = []
        if body["profile"]["eating_conditions"]:
            parts.append("condições=" + ",".join(body["profile"]["eating_conditions"]))
        if body["search"]["meal_categories"]:
            parts.append("refeições=" + ",".join(body["search"]["meal_categories"]))
        if body["search"]["preferences_text"]:
            parts.append(f'preferências="{body["search"]["preferences_text"]}"')
        if body["day_of_week"]:
            parts.append(f"dia={body['day_of_week']}")
        if body["time"]:
            parts.append(f"hora={body['time']}")
        return ", ".join(parts) or "padrões"

    parts = []

    if scenario.params.get("eating_conditions"):
        parts.append("condições=" + scenario.params["eating_conditions"])
    if scenario.params.get("latitude") is not None:
        parts.append(
            f"local={scenario.params['latitude']},{scenario.params['longitude']}"
        )
    for key, name in (
        ("dietary_suitability", "dieta"),
        ("distance", "distância"),
        ("rating", "nota"),
        ("meal_time", "refeição"),
    ):
        if scenario.params.get(key, 1) != 1:
            parts.append(f"{name}={scenario.params[key]}")
    if scenario.params.get("day_of_week"):
        parts.append(f"dia={scenario.params['day_of_week']}")
    if scenario.params.get("time"):
        parts.append(f"hora={scenario.params['time']}")
    if scenario.params.get("preferences_text"):
        parts.append(f'preferências="{scenario.params["preferences_text"]}"')

    return ", ".join(parts) or "padrões"


def render(api: str, scenarios: list[Scenario], k: int, compare: bool = True) -> str:
    lines = [f"Consulta: **{scenarios[0].query}** · k = {k}", ""]
    baselines: dict[str, list[dict]] = {}
    summary = [
        "| Cenário | Top-1 | ∩ base | Jaccard | Adeq. média | Dist. média | Nota média |",
        "|:---|:---|---:|---:|---:|---:|---:|",
    ]

    for scenario in scenarios:
        results = fetch(api, scenario, k)
        baselines.setdefault(scenario.query, results)
        baseline = baselines[scenario.query]
        intersection, jaccard = _divergence(results, baseline)

        lines.extend([
            f"### {scenario.label}",
            "",
            f"Parâmetros: {_params_description(scenario)}",
            "",
            *_table(results),
            "",
        ])
        if compare:
            lines.append(
                f"Divergência vs. base: **{intersection}/3** (Jaccard {jaccard:.2f})"
            )
            lines.append("")
            summary.append(_summary_row(scenario.label, results, baseline))

    if compare:
        lines.extend(["## Resumo", "", *summary, ""])
    return "\n".join(lines)


def ad_hoc(args: argparse.Namespace) -> Scenario:
    location = None

    if (args.lat is None) != (args.lon is None):
        raise SystemExit("informe --lat e --lon juntos")

    if args.lat is not None:
        location = {"latitude": args.lat, "longitude": args.lon}

    priorities = {
        "distance": args.distance,
        "dietary_suitability": args.dietary_suitability,
        "rating": args.rating,
        "meal_time": args.meal_time,
    }

    if args.meal_categories:
        categories = [value.strip() for value in args.meal_categories.split(",") if value.strip()]
        return Scenario(
            "Consulta avulsa",
            args.query,
            _post_body(
                eating_conditions=[
                    value.strip()
                    for value in (args.eating_conditions or "").split(",")
                    if value.strip()
                ],
                meal_categories=categories,
                preferences_text=args.preferences or "",
                priorities=priorities,
                location=location,
                day=args.day,
                time=args.time,
            ),
            method="POST",
        )

    params: dict = {}

    if args.eating_conditions:
        params["eating_conditions"] = args.eating_conditions
    if args.preferences:
        params["preferences_text"] = args.preferences
    if location:
        params.update(location)
    for key, value in priorities.items():
        if value != 1:
            params[key] = value
    if args.day:
        params["day_of_week"] = args.day
    if args.time:
        params["time"] = args.time

    return Scenario("Consulta avulsa", args.query, params)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Roda cenários de busca e imprime as tabelas em Markdown."
    )
    parser.add_argument("--suite", action="store_true", help="roda os cenários do relatório")
    parser.add_argument("--query", help="consulta avulsa")
    parser.add_argument("--k", type=int, default=3, help="tamanho da lista (padrão 3)")
    parser.add_argument("--eating-conditions", help="ids separados por vírgula")
    parser.add_argument("--preferences", help="texto de preferências")
    parser.add_argument("--lat", type=float)
    parser.add_argument("--lon", type=float)
    parser.add_argument("--distance", type=int, default=1)
    parser.add_argument("--dietary-suitability", type=int, default=1)
    parser.add_argument("--rating", type=int, default=1)
    parser.add_argument("--meal-time", type=int, default=1)
    parser.add_argument("--day", help="monday ... sunday")
    parser.add_argument("--time", help="HH:MM")
    parser.add_argument("--meal-categories", help="breakfast,lunch,snack,dinner (usa POST)")
    parser.add_argument("--api", default=DEFAULT_API)
    parser.add_argument("--output", help="grava o Markdown no arquivo")
    args = parser.parse_args()

    if args.suite and args.query:
        parser.error("use --suite ou --query, não os dois")
    if not args.suite and not args.query:
        parser.error("informe --suite ou --query")

    try:
        if args.suite:
            markdown = render(args.api, suite(), args.k)
            for query in ("frutos do mar", "marmita"):
                group = [scenario for scenario in contrast() if scenario.query == query]
                markdown += "\n" + render(args.api, group, args.k)
        else:
            scenario = ad_hoc(args)
            markdown = render(args.api, [scenario], args.k, compare=False)
    except urllib.error.URLError as error:
        raise SystemExit(f"não foi possível consultar {args.api}: {error}") from error

    if args.output:
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(markdown + "\n")
        print(f"tabelas gravadas em {args.output}")
    else:
        print(markdown)


if __name__ == "__main__":
    sys.exit(main())

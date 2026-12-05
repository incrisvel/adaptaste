# AdapTaste

Esta é uma prova de conceito (PoC) de recomendação de restaurantes para pessoas com restrições alimentares. A aplicação é construída sobre avaliações reais de restaurantes de Blumenau (SC) com técnicas de Processamento de Linguagem Natural (PLN).

## Sumário

- [Contexto e objetivo](#contexto-e-objetivo)
- [O que a aplicação faz](#o-que-a-aplicação-faz)
- [Como funciona a recomendação](#como-funciona-a-recomendação)
- [Dados](#dados)
- [Arquitetura](#arquitetura)
- [Estrutura do repositório](#estrutura-do-repositório)
- [API](#api)
- [Como executar](#como-executar)
- [Testes](#testes)

## Contexto e objetivo

Escolher onde comer é difícil para quem tem restrições alimentares (lactose, glúten, diabetes, vegetarianismo, entre outras). Notas numéricas em plataformas de avaliação dizem pouco sobre o que importa nesses casos: se o lugar tem opções adequadas e se atende bem quem tem restrição.

O AdapTaste usa o **texto** das avaliações e das descrições dos estabelecimentos para aproximar o perfil alimentar do usuário dos lugares mais adequados, combinando relevância textual com critérios práticos (distância, nota, horário de funcionamento e momento da refeição).

## O que a aplicação faz

A interface web (Angular) tem duas páginas:

- **Recomendações** (`/`): busca livre ("restaurante, prato ou cozinha"), com filtros de prioridades (adequação alimentar, distância, avaliação e momento da refeição, de 1 a 5), tipo de refeição, "aberto agora" ou em outro dia/horário, e uso da localização do navegador.
- **Perfil alimentar** (`/profile`): texto livre de restrições e preferências e seleção de condições alimentares (carregadas da API). O perfil fica salvo **apenas no navegador** (`localStorage`).

Cada resultado mostra o estabelecimento, nota, endereço, distância (quando há localização) e os critérios que compuseram a pontuação.

## Como funciona a recomendação

Fluxo completo (diagrama detalhado em [`docs/recommendation-pipeline.md`](./docs/recommendation-pipeline.md)):

1. **Consulta**: a busca digitada, o resumo do perfil e as preferências são combinados em um texto. A consulta é codificada em duas representações: embedding BERT e tokens lematizados (TF-IDF).
2. **Recuperação híbrida 2×2**: dois corpora (descrições dos estabelecimentos e avaliações) × duas representações (BERT e TF-IDF). Em cada corpus, os scores de BERT e TF-IDF são normalizados (min-max) e combinados com pesos iguais (0,5/0,5).
3. **Ranking por estabelecimento**: descrição é um documento por lugar; avaliações são agrupadas por lugar (no máximo 3 por lugar, para quantidade de avaliações não virar vantagem).
4. **Fusão dos corpora** por _Reciprocal Rank Fusion_ (RRF, k = 60).
5. **Adequação alimentar** (`dietary.py`): para cada condição escolhida, verifica se algum termo relacionado (coleção `eating_conditions`) aparece nos textos recuperados do lugar. O texto livre de preferências entra como cobertura de termos (70% condições, 30% preferências).
6. **Horário**: descarta apenas lugares comprovadamente fechados no dia/hora informados.
7. **Priorização final**: média ponderada da relevância (2/3 do peso) com os critérios do usuário (1/3): adequação alimentar, distância (Haversine), nota e adequação à refeição.

## Dados

| Item             | Descrição                                                                                                                                                                                |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fonte            | Avaliações públicas do Google Reviews e descrições dos estabelecimentos (Google Maps, TripAdvisor e resumo do Google Maps)                                                               |
| Estabelecimentos | 52 registros em `data/reviews.places.json`, equivalentes a **50 restaurantes distintos com avaliações**: um aparece duplicado (dois `id`s com o mesmo nome) e um não tem avaliações coletadas |
| Avaliações       | 34.808 registros, dos quais **20.108 têm texto** e formam o corpus indexado                                                                                                              |
| Coleta           | [Google Reviews Scraper Pro](https://github.com/georgekhananaev/google-reviews-scraper-pro) (Python + Selenium), configurado por YAML, com coleta incremental                            |
| Armazenamento    | MongoDB (`places`, `reviews`, `eating_conditions`), importado dos dumps JSON de `data/`                                                                                                     |

Descrições disponíveis: 31 lugares com `gemini_summary`, 14 com `google_maps_description` e 13 com `tripadvisor_description`; o texto usado é a união das que existirem.

Nos experimentos dos notebooks foi usada uma amostra estratificada de até 10 avaliações por estabelecimento por ano.

## Arquitetura

```mermaid
flowchart LR
    U[Usuário] --> F[Frontend<br/>Angular]
    F -->|/api| B[Backend<br/>FastAPI]
    B --> M[(MongoDB<br/>places, reviews,<br/>eating_conditions)]
    B --> A[Artefatos em disco<br/>embeddings BERT, TF-IDF,<br/>índices]
    D[Dumps JSON] --> M
    M --> P[make preprocess<br/>lematização]
    P --> G[make artifacts<br/>embeddings e TF-IDF]
    G --> A
```

## Estrutura do repositório

```
.
├── backend/
│   ├── src/
│   │   ├── application/     # rotas FastAPI, DTOs, repositório
│   │   ├── domain/          # modelos (Place, Review, horários, coordenadas)
│   │   ├── nlp/             # pré-processamento, representações, corpus, artefatos
│   │   ├── recommendation/  # engine, recuperação, fusão, dieta, horário, ranking
│   │   └── core/            # configuração e conexão com o MongoDB
│   ├── scripts/             # pré-processamento, geração de artefatos, avaliação
│   ├── tests/               # testes pytest
│   ├── .env.example         # variáveis de ambiente (copie para .env)
│   ├── data/seeds/          # condições alimentares (seed)
│   └── Makefile
├── frontend/
│   └── src/
│       └── app/
│           ├── core/        # configurações genéricas
│           ├── features/    # funcionalidades (páginas) da aplicação
│           └── shared/      # itens de interface compartilhados
├── notebooks/               # experimentos do semestre (.ipynb)
├── docs/                    # pipeline e resultados de busca
├── docker-compose.yml
├── data/                    # dumps JSON importados pelo mongo-seed
│   ├── reviews.places.json
│   ├── reviews.eating_conditions.json
│   └── reviews.reviews.json
```

## API

Base: `http://localhost:8000` (documentação interativa em `/docs`).

| Método e rota            | Descrição                                                                                                                                                                                                                                            |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GET /recommendations`   | Parâmetros: `q` (obrigatório), `k` (1–50), prioridades `dietary_suitability`, `distance`, `rating`, `meal_time` (1–5), `latitude`, `longitude`, `eating_conditions` (ids separados por vírgula), `preferences_text`, `day_of_week`, `time` (`HH:MM`) |
| `POST /recommendations`  | Corpo com `profile`, `search`, `priorities`, `location`, `day_of_week` e `time`; `k` e `q` na query string                                                                                                                                           |
| `GET /eating-conditions` | Condições alimentares disponíveis                                                                                                                                                                                                                    |
| `GET /reviews`           | Avaliações (`limit`, `place_id`)                                                                                                                                                                                                                     |

Exemplo:

```bash
curl "http://localhost:8000/recommendations?q=opções sem glúten&eating_conditions=celiac&k=5"
```

## Como executar

### Configuração (`.env`)

O backend lê as variáveis de `backend/.env`. Copie o exemplo antes de rodar fora do Docker:

```bash
cp backend/.env.example backend/.env
```

- `MONGO_URI`: conexão com o MongoDB. O exemplo aponta para `localhost:27017`, usado quando o backend roda fora do Docker. No `docker compose up` completo, o `docker-compose.yml` sobrescreve essa variável com o host `mongo`.
- `ARTIFACTS_DIR`: diretório dos artefatos gerados por `make artifacts` (o exemplo usa `artifacts`).

O `.env` é ignorado pelo git; versione apenas o `.env.example`.

### Com Docker (recomendado)

Requisitos: Docker e Docker Compose.

O `docker-compose.yml` já define `MONGO_URI`, então não é preciso criar o `.env` para esse caminho.

```bash
docker compose up --build --remove-orphans
```

| Serviço         | O que faz                                                                                                                                                      |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `mongo`         | MongoDB 7 com autenticação, dados no volume `mongo_data`.                                                                                                      |
| `mongo-seed`    | Importa os dumps nas collections `places`, `eating_conditions` e `reviews`. Pula collections já populadas. Pula collections que já têm documentos.             |
| `backend-setup` | Roda `make preprocess` e `make artifacts` para completar os textos sem lema e gerar os artefatos em `backend/artifacts/`. Pula quando os artefatos já existem. |
| `backend`       | API FastAPI via `make run` em `http://localhost:8000`.                                                                                                         |
| `frontend`      | Angular via `ng serve` em `http://localhost:4200`, com `/api` encaminhado ao backend.                                                                          |

- Frontend: <http://localhost:4200>
- API: <http://localhost:8000>
- MongoDB: `127.0.0.1:27017` (usuário `adaptaste`, senha `adaptaste123`)

A primeira execução é demorada: baixa as camadas do PyTorch, o modelo BERTimbau e calcula os embeddings de ~20 mil reviews em CPU. As execuções seguintes reaproveitam os dados e os artefatos e sobem rápido. Se o repositório já tiver `backend/artifacts/` populado, a geração é pulada de imediato.

Para recomeçar do zero (reimporta os dumps e regenera os artefatos):

Recomeçar do zero:

```bash
docker compose down -v
rm -rf backend/artifacts/*
docker compose up --build
```

O volume `hf_cache` guarda o download do BERTimbau entre execuções, então apagá-lo só força um novo download do modelo.

### Sem Docker

Requisitos: Python 3.13+, `uv`, Node.js e Docker (só para o MongoDB).

```bash
docker compose up -d mongo
docker compose run --rm mongo-seed
```

```bash
cd backend
cp .env.example .env
make install nlp-setup
make preprocess
make artifacts
make run
```

Em outro terminal:

```bash
cd frontend
npm install
npm start
```

### Comandos do backend

| Comando           | O que faz                                                       |
| ----------------- | --------------------------------------------------------------- |
| `make install`    | Instala dependências (`uv sync`)                                |
| `make nlp-setup`  | Baixa recursos do NLTK (punkt, stopwords, rslp)                 |
| `make preprocess` | Gera textos sem _stopwords_ e lematizados no MongoDB            |
| `make artifacts`  | Reconstrói embeddings, TF-IDF e índices em `backend/artifacts/` |
| `make evaluate`   | Avalia a recuperação com consultas rotuladas                    |
| `make run`        | Sobe a API com `uvicorn`                                        |

## Testes

```bash
cd backend
uv run pytest
```

Cobrem recuperação, fusão, ranking, adequação alimentar, horário de funcionamento, refeição e o corpus.

Cenários de busca com parâmetros e resultados: [`docs/resultados-busca.md`](./docs/resultados-busca.md). Para regerar as tabelas com a API no ar:

```bash
cd backend
uv run python scripts/search_scenarios.py --suite
```

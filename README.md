# AdapTaste

PoC de recomendação de restaurantes para pessoas com restrições alimentares.


## Contexto e objetivo

Inserir texto.

## Arquitetura

Inserir diagrama.

## Estrutura do repositório

```text
.
├── backend/
├── frontend/
├── notebooks/
└── README.md
```

### backend/

Proposta, estrutura, exemplos.

### frontend/

Proposta, estrutura, exemplos.

### notebooks/

Notebooks `.ipynb` de atividades desenvolvidas ao longo do semestre, usados para experimentar e entender as pipelines.

## Como executar

### Com Docker

Requisitos: Docker e Docker Compose.

```bash
docker compose up --build --remove-orphans
```

Isso sobe, nesta ordem:

| Serviço | O que faz |
| --- | --- |
| `mongo` | MongoDB 7 com autenticação, dados no volume `mongo_data`. |
| `mongo-seed` | Importa os dumps `reviews.places.json`, `reviews.eating_conditions.json` e `reviews.reviews.json` nas collections de mesmo nome do banco `reviews`. Pula collections que já têm documentos. |
| `backend-setup` | Roda `make preprocess` e `make artifacts` para completar os textos sem lema e gerar os artefatos em `backend/artifacts/`. Pula quando os artefatos já existem. |
| `backend` | API FastAPI via `make run` em `http://localhost:8000`. |
| `frontend` | Angular via `ng serve` em `http://localhost:4200`, com `/api` encaminhado para o backend. |

A primeira execução é demorada: baixa as camadas do PyTorch, o modelo BERTimbau e calcula os embeddings de ~20 mil reviews em CPU. As execuções seguintes reaproveitam os dados e os artefatos e sobem rápido. Se o repositório já tiver `backend/artifacts/` populado, a geração é pulada de imediato.

- Frontend: `http://localhost:4200`
- API: `http://localhost:8000`
- MongoDB: `127.0.0.1:27017` (usuário `adaptaste`, senha `adaptaste123`)

Para recomeçar do zero (reimporta os dumps e regenera os artefatos):

```bash
docker compose down -v
rm -rf backend/artifacts/*
docker compose up --build
```

O volume `hf_cache` guarda o download do BERTimbau entre execuções, então apagá-lo só força um novo download do modelo.

### Sem Docker

Com `uv` e Node instalados, a sequência é a mesma que o compose executa. O MongoDB e os dumps podem vir do próprio compose:

```bash
docker compose up -d mongo
docker compose run --rm mongo-seed
```

```bash
cd backend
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
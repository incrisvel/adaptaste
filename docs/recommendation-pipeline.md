# Pipeline de recomendação

```mermaid
flowchart TD
    subgraph API["API (application/router.py)"]
        GET["GET /recommendations<br/>q, prioridades, lat/lon,<br/>eating_conditions, preferences_text,<br/>day_of_week (monday..sunday), time"]
        POST["POST /recommendations<br/>profile + search + priorities + location<br/>+ day_of_week + time"]
        BUILD["POST monta a query de busca:<br/>eating_summary + preferences_text<br/>+ meal_categories"]
    end

    POST --> BUILD --> ENG
    GET --> ENG
    BUILD -->|"query, priorities, location,<br/>eating_conditions, preferences_text,<br/>meal_categories, day_of_week, time"| ENG

    subgraph ENGINE["engine.recommend"]
        ENC["1. encode_query<br/>raw / lemmatized / bert"]
        RET["2. retrieve_all<br/>2 corpora × 2 representações"]
        SCORE["3. fuse_representations<br/>normaliza BERT e TF-IDF<br/>e soma por score"]
        PLACES["4. place_rankings<br/>description → lugares<br/>review → agrupa por place_id"]
        RRF["5. fuse (RRF final)<br/>description × review"]
        FETCH["6. Mongo: names, metadata<br/>(rating, coordinates, meal_categories,<br/>opening_hours) e textos dos documentos"]
        DIET["7. dietary_suitability<br/>runtime por condição"]
        OPEN["8. filtro opening_hours<br/>descarta fechados"]
        RERANK["9. rerank<br/>normaliza relevância + nome"]
        PRIOR["10. prioritize<br/>relevância + prioridades"]
        DIAG["11. reviews_indexed<br/>(diagnóstico)"]
        TOPK["12. return ranked[:k]"]
    end

    ENG --> ENC --> RET --> SCORE --> PLACES --> RRF --> FETCH --> DIET --> OPEN --> RERANK --> PRIOR --> DIAG --> TOPK

    subgraph RETRIEVAL["candidate_retriever (2×2)"]
        DBERT["description + BERT"]
        DTFIDF["description + TF-IDF"]
        RBERT["review + BERT"]
        RTFIDF["review + TF-IDF"]
        DOCS["documents()<br/>description: 1 doc/lugar<br/>review: máx. 3 docs/lugar"]
    end

    RET --> DBERT & DTFIDF & RBERT & RTFIDF
    DBERT & DTFIDF & RBERT & RTFIDF --> DOCS --> SCORE

    subgraph STORE["MongoDB / artefatos"]
        ART["Artefatos em disco:<br/>place_index, review_index,<br/>description_*, tfidf_*"]
        COL_PLACE["places<br/>name, rating, coordinates,<br/>meal_categories, opening_hours"]
        COL_REVIEWS["reviews<br/>text_raw (documentos recuperados)"]
        COL_DIET["eating_conditions<br/>id, related_terms"]
    end

    DBERT & DTFIDF & RBERT & RTFIDF -.-> ART
    FETCH --> COL_PLACE & COL_REVIEWS
    DIAG --> COL_REVIEWS

    subgraph DIETARY["dietary.py (runtime)"]
        D_COND["eating_conditions do usuário<br/>→ related_terms do MongoDB"]
        D_TEXT["textos dos documentos<br/>recuperados por estabelecimento"]
        D_SCORE["percentual de condições atendidas<br/>+ cobertura de preferences_text"]
    end

    DIET --> D_COND & D_TEXT --> D_SCORE
    D_COND -.-> COL_DIET

    subgraph MEAL["meal_time.py"]
        M_CAT["meal_categories informadas?<br/>sim → prioriza categorias"]
        M_HOUR["não → fallback pelo horário<br/>(day_of_week/time ou agora)"]
        M_SCORE["fração de categorias do lugar<br/>compatíveis"]
    end

    PRIOR --> M_CAT & M_HOUR --> M_SCORE

    subgraph OPEN_H["opening_hours.py"]
        O_DAY["resolve dia da semana"]
        O_TIME["interpreta intervalos e 24h"]
        O_KEEP["mantém se aberto ou sem dado<br/>descarta apenas se comprovadamente fechado"]
    end

    OPEN --> O_DAY --> O_TIME --> O_KEEP

    subgraph CRITERIA["prioritize: critérios 0–1"]
        C_REL["relevance"]
        C_DIET["dietary_suitability"]
        C_DIST["distance = 1 - haversine/max"]
        C_RATE["rating / 5"]
        C_MEAL["meal_time"]
        C_SUM["média ponderada só com critérios<br/>disponíveis e peso > 0"]
    end

    PRIOR --> C_REL & C_DIET & C_DIST & C_RATE & C_MEAL --> C_SUM
```

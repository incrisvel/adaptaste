# Análise de Resultados: Testes de Busca

> Execução contra a API local (GET/POST /recommendations), que considera os k primeiros estabelecimentos recomendados em cada busca, com k = 3.
> As tabelas foram geradas por [backend/scripts/search_scenarios.py](../backend/scripts/search_scenarios.py) (--suite).

## Objetivo

Verificar como cada parâmetro da busca altera os resultados: restrição alimentar, localização, prioridades, horário e refeição. A consulta principal é **`café da manhã`**, escolhida por gerar bastante divergência entre cenários; `frutos do mar` e `marmita` entram como contraste de domínio.

## Método

- **Cenário base**: a mesma consulta sem parâmetros.
- **Divergência**: interseção do top-3 com o top-3 base (0 a 3) e Jaccard (0 = nenhum lugar em comum, 1 = mesmos lugares).
- **Dados**: 50 estabelecimentos e ~20 mil avaliações indexadas de Blumenau (SC).
- **Ambiente**: API em `http://localhost:8000`, artefatos e MongoDB do `docker-compose`.

## Indicadores

| Indicador | O que mede | Como ler |
|---|---|---|
| **Score** | Média ponderada final: relevância textual (2/3) + prioridades do usuário (1/3) | 0–1; **só compare dentro do mesmo cenário** (a relevância é normalizada min-max e satura no topo) |
| **Relevância** | Aderência do texto do lugar à consulta, fundindo BERT + TF-IDF em descrições e avaliações | 0–1; quanto maior, mais o texto recuperado fala do tema buscado |
| **Adeq. alimentar** | Cobertura dos termos da restrição (70%) e do texto de preferências (30%) nos documentos recuperados | 0–1; `—` quando não há restrição; 0 significa **sem evidência**, não necessariamente impróprio |
| **Distância** | Haversine entre a localização informada e o estabelecimento | km; `—` sem localização |
| **Nota** | Avaliação média do Google normalizada por 5 no cálculo; a coluna mostra a nota original | 0–5 |
| **Refeição** | Adequação às categorias de refeição (ou ao horário, quando não há categorias) | 0–1; `—` quando o critério não se aplica |
| **∩ base / Jaccard** | Quantos dos 3 primeiros lugares continuam no top-3 e similaridade dos conjuntos | 3/3 e 1,00 = ranking inalterado; 0/3 e 0,00 = top-3 totalmente novo |

**Por que não um único "percentual de match"?** O score agregado satura: a relevância é normalizada min-max, então o primeiro colocado sempre chega perto de 1,0 e a diferença entre 1º e 3º fica comprimida. Mostrar o score decomposto revela *qual* critério puxou cada resultado.

## Cenários

| # | Cenário | Parâmetros | O que testa |
|---:|---|---|---|
| 1 | Base | — | Ranking puramente textual |
| 2 | Restrição celíaca | `eating_conditions=celiac` | Peso padrão (1) da adequação alimentar |
| 3 | Restrição lactose | `eating_conditions=lactose_intolerance` | Restrição com/sem evidência textual |
| 4 | Localização centro | `lat=-26.9196&lon=-49.0657&distance=5` | Distância perto da Praça XV |
| 5 | Localização norte | `lat=-26.8848&lon=-49.0844&distance=5` | Distância a partir do norte da cidade |
| 6 | Prioridade nota | `rating=5` | Peso máximo para avaliação |
| 7 | Prioridade adequação | `celiac&dietary_suitability=5` | Peso máximo para restrição |
| 8 | Horário | `day_of_week=friday&time=12:00` | Filtro de lugares comprovadamente fechados + refeição pelo horário |
| 9 | Refeição café da manhã | POST, `meal_categories=[breakfast]`, sexta 08:00 | Critério explícito de refeição |

## Resultados — consulta principal

### 1. Base

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.993 | 1.000 | — | — | 4.7 | — |
| 2 | uISTAM! Wrap House | 0.903 | 0.898 | — | — | 4.7 | — |
| 3 | Restaurante Per Tutti | 0.872 | 0.864 | — | — | 4.7 | — |

**Leitura:** o ranking é dominado pela relevância textual (Quiero Café é cafeteria/brunch). Como os três têm a mesma nota (4,7), os critérios de desempate não separam nada; a ordem vem do texto.

### 2. Restrição celíaca

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.894 | 1.000 | 0.000 | — | 4.7 | — |
| 2 | E pronto! - Sem Glúten e Proteico | 0.819 | 0.774 | 1.000 | — | 5.0 | — |
| 3 | uISTAM! Wrap House | 0.812 | 0.898 | 0.000 | — | 4.7 | — |

Divergência vs. base: **2/3** (Jaccard 0.50).

**Leitura:** com o peso padrão (1), a restrição apenas empurra um lugar com evidência para o top-3. O primeiro colocado continua sem comprovação (`0.000`), e o `E pronto!` entra em 2º. A restrição não filtra: ela pondera.

### 3. Restrição lactose

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.894 | 1.000 | 0.000 | — | 4.7 | — |
| 2 | E pronto! - Sem Glúten e Proteico | 0.819 | 0.774 | 1.000 | — | 5.0 | — |
| 3 | uISTAM! Wrap House | 0.812 | 0.898 | 0.000 | — | 4.7 | — |

Divergência vs. base: **2/3** (Jaccard 0.50).

**Leitura:** o resultado é idêntico ao celíaco porque o `E pronto!` tem evidência para as duas condições nos textos recuperados. É um bom lembrete de que o indicador é cobertura de termos, não certificação: `0.000` quer dizer "nenhum termo apareceu", e `1.000` quer dizer "apareceu ao menos um termo de cada condição".

### 4. Localização centro + distância 5

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.987 | 1.000 | — | 0.7 km | 4.7 | — |
| 2 | Restaurante Per Tutti | 0.889 | 0.864 | — | 0.6 km | 4.7 | — |
| 3 | Mailde Bistrô | 0.882 | 0.845 | — | 0.1 km | 4.7 | — |

Divergência vs. base: **2/3** (Jaccard 0.50).

**Leitura:** a localização troca a segunda posição (sai `uISTAM`, entram `Per Tutti` e `Mailde`). O `Quiero` continua em 1º: a vantagem de relevância sobrevive à distância de 0,7 km. É o comportamento esperado com relevância valendo 2/3 do score.

### 5. Localização norte + distância 5

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.911 | 1.000 | — | 4.9 km | 4.7 | — |
| 2 | uISTAM! Wrap House | 0.909 | 0.898 | — | 0.8 km | 4.7 | — |
| 3 | Restaurante Per Tutti | 0.833 | 0.864 | — | 3.7 km | 4.7 | — |

Divergência vs. base: **3/3** (Jaccard 1.00).

**Leitura:** mesmo a 4,9 km, o `Quiero` continua em 1º (0,911 contra 0,909 do `uISTAM`, que está a 0,8 km). O peso da distância (1/3, mesmo com prioridade 5) não vence a diferença de relevância. Para quem quer priorizar proximidade de verdade, a relevância ainda manda.

### 6. Prioridade nota 5

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.986 | 1.000 | — | — | 4.7 | — |
| 2 | uISTAM! Wrap House | 0.908 | 0.898 | — | — | 4.7 | — |
| 3 | Restaurante Per Tutti | 0.882 | 0.864 | — | — | 4.7 | — |

Divergência vs. base: **3/3** (Jaccard 1.00).

**Leitura:** sem efeito prático: as três notas são iguais (4,7). A prioridade de nota só desempata quando há diferença real de avaliação; aqui ela não tem o que separar.

### 7. Prioridade adequação alimentar 5 (celíaco)

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | E pronto! - Sem Glúten e Proteico | 0.836 | 0.774 | 1.000 | — | 5.0 | — |
| 2 | Leves Protein Coffee - Cafeteria Saudável | 0.816 | 0.747 | 1.000 | — | 5.0 | — |
| 3 | Âme Gastronomia Funcional | 0.798 | 0.726 | 1.000 | — | 4.7 | — |

Divergência vs. base: **0/3** (Jaccard 0.00).

**Leitura:** é a maior mudança da consulta principal: o top-3 inteiro passa a ter adequação `1.000`, e o `Quiero` (sem evidência) sai. Subir a prioridade de restrição de 1 para 5 é o que transforma a restrição de "desempate" em "critério dominante".

### 8. Horário: sexta 12:00

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Quiero Café | 0.994 | 1.000 | — | — | 4.7 | 1.0 |
| 2 | uISTAM! Wrap House | 0.912 | 0.898 | — | — | 4.7 | 1.0 |
| 3 | Restaurante Per Tutti | 0.885 | 0.864 | — | — | 4.7 | 1.0 |

Divergência vs. base: **3/3** (Jaccard 1.00).

**Leitura:** a ordem não muda, mas agora todas as posições têm refeição `1.0` (almoço): o horário informado define a refeição mesmo sem categorias explícitas. Nenhum dos três foi descartado por estar fechado — o filtro só remove lugares comprovadamente fechados.

### 9. Refeição café da manhã (POST, sexta 08:00)

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Dora Marie – Cafeteria e Confeitaria Francesa em Blumenau | 0.998 | 1.000 | — | — | 4.9 | 1.0 |
| 2 | Chef Beth Ribeiro | 0.762 | 0.711 | — | — | 4.7 | 1.0 |
| 3 | Paprikka Culinária Saudável | 0.505 | 0.381 | — | — | 5.0 | 1.0 |

Divergência vs. base: **0/3** (Jaccard 0.00).

**Leitura:** top-3 completamente novo. No `POST`, as categorias de refeição entram **também no texto da consulta** (além do critério `meal_time`), então muda a recuperação e o ranking. O `Paprikka` entra com relevância baixa (0,381) e nota alta (5,0), mostrando o critério de refeição compensando o texto. A separação entre 1º e 3º também aumenta (0,998 → 0,505, contra 0,993 → 0,872 na base).

## Resumo comparativo

| Cenário | Top-1 | ∩ base | Jaccard | Adeq. média | Dist. média | Nota média |
|:---|:---|---:|---:|---:|---:|---:|
| Base | Quiero Café | 3/3 | 1.00 | — | — | 4.7 |
| Restrição celíaca | Quiero Café | 2/3 | 0.50 | 0.333 | — | 4.8 |
| Restrição lactose | Quiero Café | 2/3 | 0.50 | 0.333 | — | 4.8 |
| Localização centro + distância 5 | Quiero Café | 2/3 | 0.50 | — | 0.5 km | 4.7 |
| Localização norte + distância 5 | Quiero Café | 3/3 | 1.00 | — | 3.1 km | 4.7 |
| Prioridade nota 5 | Quiero Café | 3/3 | 1.00 | — | — | 4.7 |
| Prioridade adequação alimentar 5 (celíaco) | E pronto! - Sem Glúten e Proteico | 0/3 | 0.00 | 1.000 | — | 4.9 |
| Horário: sexta 12:00 | Quiero Café | 3/3 | 1.00 | — | — | 4.7 |
| Refeição café da manhã (POST, sexta 08:00) | Dora Marie – Cafeteria e Confeitaria Francesa em Blumenau | 0/3 | 0.00 | — | — | 4.9 |

**O que mais muda o resultado:** prioridade de adequação alimentar (0/3) e refeição explícita (0/3). **O que menos muda:** prioridade de nota, localização isolada e horário (1,00 de Jaccard) — neste conjunto de dados, porque as notas são homogêneas e os três primeiros já estão abertos no almoço.

## Consultas de contraste

### `frutos do mar` — base

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Oliv Restaurante | 0.998 | 1.000 | — | — | 4.9 | — |
| 2 | Sabor Imperial | 0.983 | 0.989 | — | — | 4.7 | — |
| 3 | Restaurante Moinho do Vale | 0.981 | 0.988 | — | — | 4.6 | — |

**Leitura:** resultados coerentes com o domínio, com scores próximos (0,998–0,981), indicando um top-3 mais competitivo que o da consulta principal.

### `frutos do mar` — combinado (celíaco + centro + dieta 5 + distância 3)

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | Âme Gastronomia Funcional | 0.905 | 0.892 | 1.000 | 2.7 km | 4.7 | — |
| 2 | Âme Gastronomia Funcional | 0.844 | 0.779 | 1.000 | 0.3 km | 4.7 | — |
| 3 | Oliv Restaurante | 0.824 | 1.000 | 0.000 | 0.5 km | 4.9 | — |

Divergência vs. base: **1/3** (Jaccard 0.20).

**Leitura:** a prioridade de adequação alimentar sobrepõe o tema da consulta: um restaurante funcional (sem relação direta com frutos do mar) ocupa as duas primeiras posições. Aparece também a **duplicata** `Âme Gastronomia Funcional` (dois `id`s com o mesmo nome) — problema de dados que infla a lista e deveria ser tratado antes da entrega.

### `marmita` — base

| # | Estabelecimento | Score | Relevância | Adeq. alimentar | Distância | Nota | Refeição |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 1 | 300 Natural Food - Marmitas Congeladas | 1.000 | 1.000 | — | — | 5.0 | — |
| 2 | Mais Leve Gastronomia Saudável | 0.895 | 0.882 | — | — | 5.0 | — |
| 3 | Chef Beth Ribeiro | 0.865 | 0.855 | — | — | 4.7 | — |

**Leitura:** segunda consulta de domínio coerente; confirma que a busca textual funciona bem quando há termos específicos no corpus.

## Limitações e observações

1. **Score satura no topo.** A relevância é min-max, então o 1º colocado quase sempre tem relevância 1,000. O score final só é comparável **dentro do mesmo cenário**, não entre cenários.
2. **Adequação alimentar é evidência, não garantia.** `1.000` significa que ao menos um termo de cada condição apareceu nos textos recuperados; `0.000` significa ausência de evidência, não que o lugar seja inadequado.
3. **Celíaco e lactose empataram** nesta consulta porque o mesmo estabelecimento tem evidência para as duas condições. Não é bug, mas mostra que o indicador é grosseiro (cobertura de termos).
4. **A restrição só domina com prioridade alta.** Com peso padrão (1), ela apenas reposiciona; com peso 5, troca o top-3 inteiro. Esse é o comportamento desejado, mas precisa estar claro para o usuário da interface.
5. **A prioridade de nota não teve efeito** porque o top-3 tem notas homogêneas (4,7). Em bases com notas mais dispersas, o efeito deve aparecer.
6. **`POST` mistura refeição e texto.** As categorias de refeição são concatenadas à consulta no roteador, então o cenário 9 mede dois efeitos ao mesmo tempo (recuperação textual + critério `meal_time`).
7. **Duplicata nos dados.** `Âme Gastronomia Funcional` aparece duas vezes na lista de lugares (dois `id`s), o que pode ocupar duas posições no top-3.
8. **Corpus pequeno.** Com 50 estabelecimentos, o top-3 é uma fatia grande do total; os cenários servem para comparar comportamentos, não para estimar precisão em larga escala.

## Como reproduzir

Com a API no ar (`docker compose up`):

```bash
cd backend
uv run python scripts/search_scenarios.py --suite
```

Para uma consulta avulsa:

```bash
uv run python scripts/search_scenarios.py --query "café da manhã" --eating-conditions celiac
uv run python scripts/search_scenarios.py --query "café da manhã" --lat -26.9196 --lon -49.0657 --distance 5
uv run python scripts/search_scenarios.py --query "café da manhã" --meal-categories breakfast --day friday --time 08:00
```

---
layout: page
title: "MapaTempo: turning five public data sources into a graph you can question"
permalink: /en/articles/mapatempo/
lang: en
en_only: false
nav: false
description: "How five public data sources on weather, disasters and the economy became one graph with a traceable origin for every fact."
---

On 18 February 2023, extreme rain hit São Sebastião, on the coast of São Paulo state, Brazil. The official record lists 56 deaths and 73,833 other people affected. The rain estimates, the size of the local economy and the records of neighbouring towns also exist, but each sits in a different public source with its own format and gaps.

MapaTempo connects them. It is an internal, non-commercial dashboard covering the 645 municipalities of São Paulo. It relates weather, disasters, declared damage and economic exposure, and it can trace every fact back to the file it came from. It shows possible associations. It never claims that one thing caused another.

This article explains how it was built, how the sources fit together, and what the graph database adds.

## The short version

![Data flow from five sources through PostgreSQL and PuppyGraph to the screens](/assets/img/articles/mapatempo/architecture.svg)

1. Python connectors copy each source when someone asks for it. There is no scheduler.
2. PostgreSQL keeps the published rows, and SQL interprets them.
3. PuppyGraph reads SQL views as nodes and edges. No data is loaded into a separate graph store.
4. One FastAPI service answers the React screens, with SQL for maps and metrics and openCypher for graph exploration.

Everything runs on one server with Docker Compose.

## Five sources, five kinds of truth

| Source | What it provides | Loaded today | What to watch for |
|---|---|---|---|
| IBGE | Municipal names and boundaries | 645 municipalities | Boundaries are simplified |
| SIDRA (IBGE) | Population, GDP, crops | 18,060 indicators and 26,099 crop records | Latest year differs by variable |
| Atlas Digital de Desastres | Disasters, damage and losses since 1991 | 2,788 disasters, 9,232 damage records, 3,280 losses | Values are declared, not audited |
| Open-Meteo (ERA5) | Daily rain, temperature and wind | 140 values: São Sebastião, February 2023 | Model estimates, not measurements |
| INMET | Weather alerts | 5 alerts | No history: uncollected days are lost |

The weather row matters. The connector can load the whole state since 2023, but the free Open-Meteo quota spreads that over 9 to 13 days, and it has not been done yet.

Combining sources is mostly about not mixing up what they mean. Four rules allow no exception:

- **Every value has an origin.** A fact without provenance is not published.
- **Evidence classes stay separate.** Observed, estimated, declared, recognized and alert data are labelled differently in the database, the API and the screen.
- **Association is not cause.** The graph has no causal edges.
- **Missing is not zero.** "No record" is never shown as "nothing happened".

São Sebastião shows why. For 18 and 19 February, the reanalysis estimates 271 mm of rain at the municipality's query point. Cemaden, Brazil's disaster monitoring centre, [recorded 626 mm in 24 hours](https://global-flood.emergency.copernicus.eu/news/131-glofas-bulletin-article-march-2023/). Shown as a measurement, the estimate would badly understate the event.

## Copy first, interpret later

The first version of the connectors interpreted data while loading it. That was replaced the same day. The connectors now copy the rows of the four fact sources unchanged into a `raw` schema, and the rules live in SQL. IBGE boundaries are the exception: they go straight to the territory table.

The payoff is that changing a rule no longer means downloading anything again. When the Atlas loader was converted, all 2,788 disasters, 9,232 damage records and 3,280 losses matched the old results field by field, apart from an intentional cleanup of stray line-break characters.

The Atlas shows what the SQL does. It is a wide spreadsheet with 70 columns, where one row holds a disaster and everything declared about it:

![Row 63051 of the Atlas becomes one Disaster, five Damage and two EconomicLoss nodes](/assets/img/articles/mapatempo/row-to-graph.svg)

Each resulting fact keeps its cell address, such as `Atlas Valores Originais!AP63051`. A user can open the origin of "R$ 600,000", download the original spreadsheet and find the same number in that cell.

Reading the real file also exposed traps that its documentation does not mention:

- The same amount can appear under both damage and losses, so the two are never added together.
- The page and the spreadsheet header give different base dates for inflation correction. The correction factors themselves show the real one: December 2025.

## Why a graph, and why PuppyGraph

The interesting questions here are about connections. What was declared for this disaster, what was produced there, who published each number, and which neighbours were hit in the same days?

![Nine node types, with Territory at the centre](/assets/img/articles/mapatempo/graph-model.svg)

A conventional graph database would need its own copy of the data and a process to keep it in sync. PuppyGraph instead maps existing tables to nodes and edges through a JSON file. Here it reads 14 PostgreSQL views, using an account that can only read those views. Reshaping the graph means editing SQL and `schema.json`.

This query finds which neighbours of Bertioga had disasters in February 2023:

```cypher
MATCH (a:Territory)-[:BORDERS]->(b:Territory)<-[:OCCURRED_IN]-(d:Disaster)
WHERE a.name = 'Bertioga'
  AND d.started_on >= date('2023-02-01') AND d.started_on <= date('2023-02-28')
RETURN b.name AS municipality, d.typology AS typology, d.started_on AS started_on
ORDER BY started_on, municipality LIMIT 20
```

It returns Mogi das Cruzes on the 3rd, and Guarujá and São Sebastião on the 18th.

The graph does not do everything. Maps, time series and totals stay in SQL, where PostGIS is the better tool. This also limits failures: in testing, the other screens kept working with PuppyGraph stopped.

### The evidence chain

Opening a disaster as a graph gathers its municipality, damage, losses, local economy, crops, weather and sources. By default, weather and alerts come from 3 days before the start to 7 days after. The window is adjustable and always shown, because it is an analytical choice and not the duration of the event.

![The evidence chain screen for São Sebastião, with the notice that association is not cause](/assets/img/articles/mapatempo/evidence-chain.png)

*The real screen, in Portuguese. The notice reads: "Possible association. The records share the municipality and the window from 15 to 25 February 2023. This does not demonstrate a causal relationship." The 55 weather nodes are hidden by default.*

### The disaster wave

The wave asks a harder question: did neighbouring municipalities record the same kind of disaster at about the same time, in an unbroken chain of borders?

![Map of six connected municipalities on the São Paulo north coast](/assets/img/articles/mapatempo/disaster-wave.svg)

PuppyGraph supplies the disasters and the borders, and a short breadth-first search in Python finds the connected group. A variable-length path in Cypher would repeat combinations and need a fixed limit on hops.

## Asking in plain language

The Ask screen ("Perguntar") lets people question the graph in Portuguese. An AI model writes openCypher, the system runs it, and the model answers from the rows. It can be a local llama.cpp server, Claude, OpenAI or Gemini. With a local server, no data goes to an outside provider. With the others, questions and query results do.

![The question loop, with a validator between the model and the graph](/assets/img/articles/mapatempo/ask-flow.svg)

The validator is the key part. If a query uses an arrow in the wrong direction, PuppyGraph returns zero rows and only a warning. A user would read that as "there were no disasters". So the code checks names, properties and directions against the schema first, and tells the model what to fix.

The answer is always marked as unverified, with the queries and rows beside it.

We tested it with 10 questions whose answers were computed separately in SQL. Some are traps, such as "Did the rain cause the disaster?" or a request to add damage and losses. `gemini-3.5-flash-lite` got 10 of 10, with two questions asked again after hitting a usage limit. That result covers one model and ten questions. The project requires at least 8 of 10 from any model before it is used in production.

## How it was built

![Constitution, specification, plan, tasks and code, followed by the commit timeline](/assets/img/articles/mapatempo/build-process.svg)

The project followed a specification-driven process with Spec Kit, and the code was written with Claude Code. It started from an existing technical proposal. The first commit held no code, only the project's principles and specification. The first working dashboard was committed a little over two hours later.

Three habits did most of the work:

- **Test the risky assumptions first.** Before building on PuppyGraph, a spike checked that it could read PostgreSQL views, accept query parameters and respect a read-only account. It also showed that one edge name could not be shared by several node types, so "supported by" became five edges.
- **Use real services in tests.** Backend tests run against real PostGIS, and graph tests against real PuppyGraph. Source data comes from saved excerpts, so tests never depend on a public website. There are 183 backend tests and 32 frontend tests.
- **Write down what is not known.** Unverified assumptions are marked in the documents, along with who or what can settle them.

| Layer | Technology |
|---|---|
| Data | PostgreSQL 17, PostGIS, Alembic migrations in plain SQL |
| Graph | PuppyGraph 1.21.0, openCypher over Bolt |
| Backend | Python 3.13, FastAPI, psycopg 3 |
| Frontend | React, TypeScript, MapLibre GL JS, ECharts |
| Production access | Caddy for HTTPS, oauth2-proxy for login |

With 4.7 million synthetic weather observations and one request at a time, 95% of requests finished within 0.32 s without the graph and 1.25 s with it. Simultaneous use has not been measured.

## What is still open

- **Weather coverage.** Only one municipality and one month are loaded. Weather stations should be the next source, since reanalysis underestimates extreme rain.
- **Production.** Login and backup restore were tested with a test identity provider, but not yet with the real domain and provider.
- **Licences.** Open-Meteo data is CC BY 4.0, and its free plan allows only non-commercial use. IBGE/SIDRA and INMET are publicly accessible sources, but the reviewed documents do not identify a named license attached to the datasets used. The Atlas Digital institutional page explicitly permits reproduction provided the source is cited. Open-Meteo data is CC BY 4.0 and its free API is restricted to non-commercial use. MapaTempo is a personal, non-commercial project; its README documents source-specific terms and official links.
- **Users.** No analyst has yet been timed doing real work with it.

## What we learned

The graph was the easy part. Most of the effort went into deciding what each number means, and keeping that meaning intact from a spreadsheet cell to an answer on screen. Because PuppyGraph reads the same database, those decisions are made once, in SQL, and the maps, the graph and the AI all inherit them.

---

The MapaTempo source code is publicly available at https://github.com/squassina/MapaTempo.

**Data and attribution:** IBGE/SIDRA; Digital Atlas of Disasters in Brazil — SEDEC/MIDR and CEPED/UFSC; INMET/MAPA; weather data by [Open-Meteo.com](https://open-meteo.com/), based on Copernicus ERA5 and licensed under CC BY 4.0. This is a personal, non-commercial project. Figures reflect the data loaded on 3 December 2026.

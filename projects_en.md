---
layout: page
title: Selected Work
permalink: /en/projects/
lang: en
nav: true
nav_order: 2
description: "Case studies by Ricardo Squassina Lee in network security, data integration, enterprise AI, and software engineering."
---

A selection of functional systems and independent projects that demonstrate architecture, engineering, and product decisions in practice. The purpose is not to list every technology used, but to explain the problems, technical choices, boundaries, and implemented outcomes.

## Case studies

<a id="post-ai-tpm-toolbox"></a>
### Post-AI TPM Toolbox — AI-Assisted Project Delivery

**[Source code on GitHub](https://github.com/squassina/post-ai-tpm-toolbox)** · [Case study](https://github.com/squassina/post-ai-tpm-toolbox/blob/main/docs/case-study.md)

AI makes drafts cheap. Deciding what is worth building, and agreeing on it with the customer, is still work for people. This guide and starter kit help Technical Project Managers run customer projects on that split: AI drafts, people decide. The process combines ideas from Shape Up, Microsoft's engineering playbook, and the Agile Manifesto.

**What happened when the toolbox was built by its own rule**

- **The first draft was too big.** The kit ran in a container that needed a 2 GB build and a second sign-in before the first document. The container was removed, and the documentation says what protection was lost.
- **A promise was not true.** The kit said AI asks before it publishes. A test with real connections showed that the rules covered one of the 19 GitHub tools that write. They were rewritten and tested again.
- **The checks did not check.** Deleting a safety rule did not make them fail. They now require the main rules.

**Process decisions**

- Starts with a Game Plan and a Spike, followed by three-week cycles of Shape, Bet, Build Sprint, and Refresh.
- Each phase defines its inputs, owner, completion criterion, and who accepts the result.
- Claude Code commands produce the drafts and proceed only when the project records that the customer agreement allows AI. The templates can also be filled in without AI.

**Boundaries**

The three-week cycle is a proposal, not a measured result. The case study covers the toolbox itself, with no customer and no time measurement. The settings reduce risk but do not isolate data: secrets must stay out of the project folder.

<a id="executive-decision-os"></a>
### Executive Decision OS — Structured Challenge for Business Decisions

**[Source code on GitHub](https://github.com/squassina/executive-decision-os)** · [Complete example](https://github.com/squassina/executive-decision-os/blob/master/docs/example-decision.md)

A single AI conversation often agrees with the person asking. This Claude Code plugin makes it argue first: it checks the numbers, asks the affected executive roles, tests their claims with a Counter-Agent, and compares the plan with a smaller step. The decision stays with the person.

**Design decisions**

- **Separate opinions.** In the blind council, each role runs without seeing the others, because the first opinion anchors the rest.
- **Missing data stays missing.** A gap is marked and named. It is never filled with an invented number or counted as agreement.
- **Human approval.** Every answer ends as pending, with options, stop rules and any dissent kept.
- **Test cases.** Nine cases check, for example, that a wrong runway is corrected and that nobody signs for an absent partner.

**Boundaries**

All roles run on one model, so their agreement is not independent confirmation. The plugin gives analysis, not legal, tax or financial advice, and it approves and executes nothing. Results of the test cases are not published yet.

<a id="openshield"></a>
### OpenShield — Network Security & Privacy Platform

**[Source code on GitHub](https://github.com/squassina/OpenShield)** · [Open demo](https://ricardo.squassina.ia.br/OpenShield/) · [Technical article](/en/articles/openshield/) · Self-hosted application for residential networks and small offices.

OpenShield brings network visibility, DNS privacy, incident correlation, and bounded response into one interface. It integrates with existing tools rather than replacing a firewall, DNS resolver, IDS, or SIEM. Its design emphasizes local operation, separation between collection and control, and reversible actions.

<figure class="project-screenshot">
  <img src="/assets/img/articles/openshield/policies.png" alt="Real OpenShield Policies and Audit screen, with L0 Observe selected and the execution simulator using a demo network." loading="lazy">
  <figcaption>Real Policies &amp; Audit screen. The autonomy ceiling is L0 (Observe), and the displayed execution is simulated with no live gateway.</figcaption>
</figure>

**Architecture decisions**

- React, Vite, and Tailwind CSS web interface.
- Local Node.js/Express/TypeScript BFF with SQLite WAL persistence.
- Separate Python/FastAPI ingestion service, with SQLite persistence and a versioned API contract.
- Native OpenWrt integration through LuCI/ubus, plus DNS and security integrations such as Pi-hole and AdGuard Home.
- Local-first inference with Ollama; optional cloud integration with minimized and sanitized context.
- Deterministic policies with autonomy levels, temporary actions, TTL, rollback, and an emergency stop.

**Validation and boundaries**

The OpenWrt integration path was checked against OpenWrt 25.12.6 in a disposable virtual machine. DNS integrations were exercised with Pi-hole FTL 6.9 and AdGuard Home containers. This supports the tested integration scenarios; it is not a certification of operation on physical routers or enforcement in production networks.

<a id="mapatempo"></a>
### MapaTempo — Public Data & Geospatial Graph Intelligence

**[Source code on GitHub](https://github.com/squassina/MapaTempo)** · [Technical article](/en/articles/mapatempo/)

A personal, non-commercial public-data integration dashboard connecting weather, disasters, declared damage, and economic exposure across municipalities in São Paulo state. Every fact retains its source reference. The system identifies possible associations and does not infer causality.

<figure class="project-screenshot">
  <img src="/assets/img/articles/mapatempo/evidence-chain.png" alt="Real MapaTempo evidence-chain screen relating the São Sebastião disaster to records, damage, local economy, and weather data." loading="lazy">
  <figcaption>Real evidence-chain screen for São Sebastião. The interface makes clear that sharing a municipality and time window does not demonstrate causality.</figcaption>
</figure>

**Architecture decisions**

- Python connectors for IBGE, SIDRA, the Digital Atlas of Disasters, Open-Meteo (ERA5 reanalysis), and INMET.
- PostgreSQL and PostGIS for persistence, geospatial queries, time series, and metrics.
- PuppyGraph maps existing SQL views into nodes and edges; it does not maintain a separate copy of the data.
- FastAPI backend and React frontend, with services orchestrated through Docker Compose.
- Natural-language questions translated into openCypher, with schema validation and analytical safeguards.

**Data coverage and interpretation**

The reference territory contains 645 municipalities, but this does not mean every source has complete coverage for every municipality and period. In the data snapshot documented on 3 December 2026, the Open-Meteo integration contained 140 daily values for São Sebastião in February 2023; the statewide load from 2023 onward had not yet been completed. INMET provides current alerts, not a complete historical series before collection began. SIDRA indicators vary by the latest reference available for each variable. Atlas damage and loss amounts are declared, not audited; categories that may represent the same amount must not be added together.

**Sources, attribution, and use**

- IBGE/SIDRA and INMET: publicly accessible data; the reviewed documents do not identify a general named license attached to the tables and datasets used. The project retains source attribution and provenance references.
- Digital Atlas of Disasters: its institutional page permits total or partial reproduction of platform data provided the source is cited.
- Open-Meteo: data under CC BY 4.0, with attribution. The free API plan is for non-commercial use. MapaTempo remains a personal, non-commercial project; incorporation into a paid product, client service, commercial operation, ad-supported website, or commercial promotion requires a fresh assessment and an appropriate plan or permission.

<a id="techjobscout-lite"></a>
### TechJobScout Lite — AI-Assisted Job Discovery & CV Matching

**[Source code on GitHub](https://github.com/squassina/TechJobScout-lite)** · [Open application](https://ricardo.squassina.ia.br/TechJobScout-lite/) · [Technical article](/en/articles/techjobscout/)

A static application for job discovery, explainable matching between a resume and a job description, and interview preparation. The project has no application server, database, account system, or telemetry service.

<figure class="project-screenshot">
  <img src="/assets/img/projects/techjobscout-lite/candidate-profile.png" alt="Real TechJobScout Lite Candidate step with CV import and a structured professional profile." loading="lazy">
  <figcaption>Candidate-step capture from the deployed application. The Candidate step imports a resume and organizes its professional information into a structured profile used as the basis for job matching.</figcaption>
</figure>

**Architecture decisions**

- HTML, CSS, and JavaScript running in the browser; session data stays in memory.
- Integrates with public APIs from Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee, and Gupy.
- Evidence-based Fit Score with explicit criteria, components, and assessment coverage. It is not a hiring prediction.
- Direct integration with AI providers. Resume and job content are sent only after explicit per-operation consent; requests go from the browser directly to the selected provider.
- API keys stay in memory by default; LocalStorage persistence requires opt-in and is not encrypted.
- STAR interview preparation and export of material for AI-assisted development tools.

<a id="agent-flow"></a>
### Agent Flow — LLM Agent & Workflow Orchestration

**[Source code on GitHub](https://github.com/squassina/agent-flow)** · [Lite demonstration](https://ricardo.squassina.ia.br/agent-flow/)

A platform to register LLM-based agents, chain them into multi-step workflows, execute flows, and track history and model usage. The Full edition is the primary implementation; the Lite edition is a static browser demonstration.

<figure class="project-screenshot">
  <img src="/assets/img/projects/agent-flow/agent-configuration.png" alt="Real Agent Flow Full agent configuration screen with Gemini's model list and provider authentication responses." loading="lazy">
  <figcaption>Real Agent Flow Full screen. Gemini's model catalog returned 51 options in this session; OpenAI and Anthropic returned 401 (authentication rejected) in the captured environment. This demonstrates real provider endpoint requests and surfaced authentication failures, not a successful agent run.</figcaption>
</figure>

**Full — primary implementation**

- Docker Compose with FastAPI backend, Streamlit interface, and SQLite persistence.
- Multi-provider integration through LiteLLM.
- Configurable agents, chained flows, tools, and multi-step execution.
- Persistent per-agent memory and shared context across workflow steps.
- Execution history, token usage, and estimated model costs.

**Lite — browser demonstration**

- Static application with no backend and direct provider calls.
- Browser LocalStorage for data storage.
- Token reports, without USD cost calculation.
- No server-side tools, persistent per-agent memory, or shared context from the Full edition.

## Other selected projects

### [zero-ETL](https://github.com/squassina/zero-ETL)

An experiment that queries PostgreSQL and ClickHouse as a single graph in PuppyGraph, without copying the data into a graph database. It uses public UK property-sales and company data, keeps the company dataset as published, and documents the limitations found. It includes a local LLM for asking questions of the graph.

### [XadrezMestre](https://github.com/squassina/XadrezMestre)

A React/TypeScript chess and training application with engine integration, move analysis, tactical exercises, and Portuguese/English UI.

- [Application](https://ricardo.squassina.ia.br/XadrezMestre/)

### [CV-JD-Match](https://github.com/squassina/CV-JD-Match)

A client-side tool that compares a resume with a job description using LLMs, explains strengths and gaps, and generates tailored documents. Provider calls happen directly from the browser; a compatible local endpoint can also be used.

- [Application](https://ricardo.squassina.ia.br/CV-JD-Match/)

### [PromptGen](https://github.com/squassina/PromptGen)

A web prompt builder that turns plain-language objectives into structured, editable instructions. It runs in the browser and keeps work local.

- [Application](https://ricardo.squassina.ia.br/PromptGen/)

### [Career Map](https://github.com/squassina/mapa-de-carreira)

An exploratory career-reflection tool combining RIASEC, Schein's career anchors, and DISC references. It is a reflection and decision-support aid, not a clinically or psychometrically validated instrument.

- [Application](https://ricardo.squassina.ia.br/mapa-de-carreira/)

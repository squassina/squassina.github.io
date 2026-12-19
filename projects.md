---
layout: page
title: Projetos
permalink: /projects/
lang: pt-BR
nav: true
nav_order: 2
description: "Estudos de caso de Ricardo Squassina Lee em segurança de rede, integração de dados, IA corporativa e engenharia de software."
---

Uma seleção de sistemas funcionais e projetos autorais que demonstram decisões de arquitetura, engenharia e produto na prática. O objetivo não é listar todas as tecnologias utilizadas, mas explicar os problemas, as escolhas técnicas, os limites e os resultados implementados.

## Estudos de caso

<a id="openshield"></a>
### OpenShield — Network Security & Privacy Platform

**[Código-fonte no GitHub](https://github.com/squassina/OpenShield)** · Aplicação auto-hospedada para redes residenciais e pequenos escritórios.

O OpenShield reúne visibilidade de rede, privacidade DNS, correlação de incidentes e resposta controlada em uma única interface. Integra ferramentas existentes em vez de substituir firewall, resolvedor DNS, IDS ou SIEM. O desenho prioriza operação local, separação entre coleta e controle e ações reversíveis.

<figure class="project-screenshot">
  <img src="/assets/img/projects/openshield/policies-audit.png" alt="Tela real Policies and Audit do OpenShield, com nível L0 Observe e simulador de execução usando uma rede demonstrativa." loading="lazy">
  <figcaption>Captura real do painel Policies &amp; Audit. O teto de autonomia está em L0 (Observe) e a execução exibida é simulada, sem gateway ativo.</figcaption>
</figure>

**Decisões de arquitetura**

- Interface web em React, Vite e Tailwind CSS.
- BFF local em Node.js, Express e TypeScript, com persistência SQLite em modo WAL.
- Serviço separado de ingestão em Python/FastAPI, com persistência SQLite e contrato de API versionado.
- Integração nativa com OpenWrt por LuCI/ubus, além de integrações DNS e segurança como Pi-hole e AdGuard Home.
- Inferência local-first com Ollama; integração cloud opcional com contexto minimizado e sanitizado.
- Políticas determinísticas com níveis de autonomia, ações temporárias, TTL, reversão e parada de emergência.

**Validação e limites**

O caminho de integração OpenWrt foi verificado com OpenWrt 25.12.6 em máquina virtual descartável. Integrações DNS foram exercitadas com Pi-hole FTL 6.9 e AdGuard Home em contêineres. Isso comprova os cenários de integração testados, não uma certificação de operação em roteadores físicos ou de enforcement em redes de produção.

<a id="mapatempo"></a>
### MapaTempo — Public Data & Geospatial Graph Intelligence

**[Código-fonte no GitHub](https://github.com/squassina/MapaTempo)** · [Artigo técnico](/articles/mapatempo/)

Projeto pessoal e não comercial: dashboard de integração de dados públicos para relacionar clima, desastres, danos declarados e exposição econômica nos municípios de São Paulo. Cada fato mantém referência à origem. O sistema identifica associações possíveis, sem inferir causalidade.

<figure class="project-screenshot">
  <img src="/assets/img/projects/mapatempo/evidence-chain.png" alt="Tela real da cadeia de evidências do MapaTempo, relacionando o desastre de São Sebastião a registros, danos, economia e dados meteorológicos." loading="lazy">
  <figcaption>Captura real da cadeia de evidências para São Sebastião. A interface explicita que compartilhar município e janela temporal não demonstra causalidade.</figcaption>
</figure>

**Decisões de arquitetura**

- Conectores Python para IBGE, SIDRA, Atlas Digital de Desastres, Open-Meteo (reanálise ERA5) e INMET.
- PostgreSQL e PostGIS para persistência, consultas geoespaciais, séries temporais e métricas.
- PuppyGraph mapeia views SQL existentes em nós e arestas; não mantém uma cópia separada dos dados.
- Backend FastAPI e frontend React, com execução e serviços organizados por Docker Compose.
- Consultas em linguagem natural convertidas em openCypher, com validação de schema e salvaguardas analíticas.

**Cobertura e interpretação dos dados**

A malha territorial de referência contém os 645 municípios paulistas, mas isso não significa cobertura completa de todas as fontes para todos os municípios e períodos. No snapshot documentado em 3 de dezembro de 2026, a integração Open-Meteo continha 140 valores diários para São Sebastião em fevereiro de 2023; a carga estadual desde 2023 ainda não estava concluída. O INMET disponibiliza avisos vigentes, não um histórico completo anterior à coleta. Indicadores SIDRA variam conforme a última referência publicada para cada variável. Danos e perdas do Atlas são valores declarados e não auditados; categorias que podem representar o mesmo montante não devem ser somadas.

**Fontes, atribuição e uso**

- IBGE/SIDRA e INMET: dados de acesso público; os documentos consultados não identificam uma licença nominal geral anexada às tabelas e bases utilizadas. O projeto mantém atribuição à fonte e referência de origem.
- Atlas Digital de Desastres: a página institucional permite reprodução total ou parcial dos dados desde que a fonte seja citada.
- Open-Meteo: dados sob CC BY 4.0, com atribuição. O plano gratuito da API é para uso não comercial. O MapaTempo permanece um projeto pessoal e não comercial; qualquer incorporação em produto pago, serviço para clientes, operação comercial, site com publicidade ou promoção comercial exige nova avaliação e um plano ou permissão adequada.

<a id="agent-flow"></a>
### Agent Flow — LLM Agent & Workflow Orchestration

**[Código-fonte no GitHub](https://github.com/squassina/agent-flow)** · [Demonstração Lite](https://ricardo.squassina.ia.br/agent-flow/)

Plataforma para registrar agentes baseados em LLM, encadeá-los em workflows multi-etapas, executar fluxos e acompanhar o histórico e o consumo de modelos. A versão Full é a implementação principal; a versão Lite é uma demonstração estática no navegador.

<figure class="project-screenshot">
  <img src="/assets/img/projects/agent-flow/agent-configuration.png" alt="Tela real de configuração de agente do Agent Flow Full, com lista de modelos Gemini e respostas de autenticação dos provedores." loading="lazy">
  <figcaption>Captura real do Agent Flow Full. A lista de modelos do Gemini retornou 51 opções na sessão; OpenAI e Anthropic responderam 401 (autenticação recusada) no ambiente da captura. Isso demonstra consultas aos endpoints reais e exposição dos erros de autenticação, não uma execução bem-sucedida de agentes.</figcaption>
</figure>

**Full — implementação principal**

- Docker Compose com backend FastAPI, interface Streamlit e persistência SQLite.
- Integração multi-provedor por LiteLLM.
- Agentes configuráveis, fluxos encadeados, ferramentas e execução multi-etapas.
- Memória persistente por agente e contexto compartilhado entre etapas do fluxo.
- Histórico de execução, consumo de tokens e custos estimados por modelo.

**Lite — demonstração no navegador**

- Aplicação estática, sem backend, com chamadas diretas aos provedores.
- Armazenamento no LocalStorage do navegador.
- Relatórios de tokens, sem cálculo de custos em USD.
- Não inclui ferramentas server-side, memória persistente por agente ou contexto compartilhado da versão Full.

<a id="techjobscout-lite"></a>
### TechJobScout Lite — AI-Assisted Job Discovery & CV Matching

**[Código-fonte no GitHub](https://github.com/squassina/TechJobScout-lite)** · [Abrir aplicação](https://ricardo.squassina.ia.br/TechJobScout-lite/)

Aplicação estática para descoberta de vagas, comparação explicável entre currículo e descrição de vaga e preparação para entrevistas. O projeto não opera backend, banco de dados, sistema de contas ou telemetria.

<figure class="project-screenshot">
  <img src="/assets/img/projects/techjobscout-lite/candidate-profile.png" alt="Tela real da etapa Candidate do TechJobScout Lite, com importação de currículo e perfil profissional estruturado." loading="lazy">
  <figcaption>Captura da etapa Candidate da aplicação publicada. A etapa Candidate importa o currículo e organiza as informações profissionais em um perfil estruturado, que serve de base para a comparação com vagas.</figcaption>
</figure>

**Decisões de arquitetura**

- HTML, CSS e JavaScript executados no navegador; dados de sessão permanecem em memória.
- Integração com APIs públicas de Greenhouse, Ashby, Lever, Workable, SmartRecruiters, Recruitee e Gupy.
- Fit Score baseado em critérios explícitos, com componentes, evidências e cobertura da avaliação exibidos separadamente. Não é previsão de contratação.
- Integração direta com provedores de IA. Currículo e conteúdo da vaga só são enviados após consentimento explícito para cada operação; o envio ocorre diretamente do navegador ao provedor escolhido.
- API keys permanecem em memória por padrão; a persistência em LocalStorage exige opt-in e não é criptografada.
- Preparação de histórias STAR e exportação de material para ferramentas de desenvolvimento assistido por IA.

## Outros projetos selecionados

### [CV-JD-Match](https://github.com/squassina/CV-JD-Match)

Ferramenta client-side para comparar currículo e descrição de vaga com apoio de LLM, apresentar pontos de aderência e lacunas e gerar documentos adaptados. A comunicação com o provedor de IA ocorre diretamente do navegador; também pode utilizar um endpoint local compatível.

- [Aplicação](https://ricardo.squassina.ia.br/CV-JD-Match/)

### [PromptGen](https://github.com/squassina/PromptGen)

Construtor web de prompts que transforma objetivos descritos em linguagem natural em instruções estruturadas e editáveis. Executa no navegador e mantém o trabalho localmente.

- [Aplicação](https://ricardo.squassina.ia.br/PromptGen/)

### [XadrezMestre](https://github.com/squassina/XadrezMestre)

Aplicação React/TypeScript de xadrez e treinamento, com integração a engine, análise de movimentos, exercícios táticos e interface em português e inglês.

- [Aplicação](https://ricardo.squassina.ia.br/XadrezMestre/)

### [Mapa de Carreira](https://github.com/squassina/mapa-de-carreira)

Ferramenta exploratória de apoio à reflexão de carreira que combina referências RIASEC, âncoras de carreira de Schein e DISC. É um recurso de reflexão e tomada de decisão, não um instrumento psicométrico ou clínico validado.

### [auto-model](https://github.com/squassina/auto-model)

Ferramenta leve de roteamento de eventos GitHub para selecionar modelos conforme a tarefa e as capacidades necessárias. O foco é separar decisão de roteamento da execução do provedor.


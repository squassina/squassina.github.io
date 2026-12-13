---
layout: page
title: "MapaTempo: transformando cinco fontes de dados públicos em um grafo que você pode consultar"
permalink: /articles/mapatempo/
lang: pt-BR
nav: false
description: "Como cinco fontes públicas sobre clima, desastres e economia viraram um grafo rastreável por fato."
---

Em 18 de fevereiro de 2023, chuvas extremas atingiram São Sebastião, no litoral de São Paulo. O registro oficial lista 56 mortes e 73.833 pessoas afetadas. Estimativas de chuva, tamanho da economia local e registros dos municípios vizinhos também existem, mas cada dado está em uma fonte pública diferente, com formato e lacunas próprias.

O MapaTempo conecta essas informações. É um painel interno e não comercial que cobre os 645 municípios paulistas. Ele relaciona clima, desastres, danos declarados e exposição econômica, e permite rastrear cada fato até o arquivo de origem. Mostra associações possíveis. Nunca afirma que uma coisa causou outra.

Este artigo explica a construção, a integração das fontes e o que o banco de grafos acrescenta.

## Versão curta

![Fluxo de cinco fontes por PostgreSQL e PuppyGraph até as telas](/assets/img/articles/mapatempo/architecture.svg)

1. Conectores Python copiam cada fonte quando alguém solicita. Não há agendamento.
2. O PostgreSQL conserva os dados publicados e o SQL interpreta os dados.
3. O PuppyGraph lê views SQL como nós e arestas. Não há cópia separada em outro banco de grafos.
4. Um serviço FastAPI atende às telas React, usando SQL para mapas e métricas e openCypher para exploração.

Tudo roda em um servidor com Docker Compose.

## Cinco fontes, cinco tipos de verdade

| Fonte | O que fornece | Dados carregados | Cuidados |
|---|---|---|---|
| IBGE | Nomes e limites municipais | 645 municípios | Limites simplificados |
| SIDRA (IBGE) | População, PIB e lavouras | 18.060 indicadores e 26.099 registros agrícolas | Último ano varia por variável |
| Atlas Digital de Desastres | Desastres, danos e perdas desde 1991 | 2.788 desastres, 9.232 danos e 3.280 perdas | Valores declarados, não auditados |
| Open-Meteo (ERA5) | Chuva, temperatura e vento diários | 140 valores: São Sebastião, fevereiro de 2023 | Estimativas de modelo, não medições |
| INMET | Alertas meteorológicos | 5 alertas | Sem histórico: dias não coletados são perdidos |

A linha meteorológica exige atenção. O conector pode carregar todo o estado desde 2023, mas a cota gratuita do Open-Meteo distribui essa carga entre 9 e 13 dias. A carga completa ainda não foi feita.

Combinar fontes trata principalmente de não misturar seus significados. Quatro regras não admitem exceção:

- **Todo valor tem origem.** Um fato sem procedência não é publicado.
- **Classes de evidência ficam separadas.** Dados observados, estimados, declarados, reconhecidos e alertas são identificados de forma diferente no banco, API e tela.
- **Associação não é causa.** O grafo não tem arestas causais.
- **Falta não significa zero.** "Sem registro" nunca é mostrado como "nada aconteceu".

São Sebastião mostra por quê. Para 18 e 19 de fevereiro, a reanálise estima 271 mm de chuva no ponto consultado do município. O Cemaden registrou 626 mm em 24 horas. Mostrar essa estimativa como medida subestimaria gravemente o evento.

## Copiar primeiro, interpretar depois

A primeira versão dos conectores interpretava dados enquanto os carregava. Ela foi substituída no mesmo dia. Agora os conectores copiam linhas das quatro fontes de fatos sem alteração para um schema `raw`, e as regras ficam no SQL. Os limites do IBGE são exceção: vão diretamente à tabela de territórios.

Assim, mudar uma regra não exige baixar os dados novamente. Quando o carregador do Atlas foi convertido, todos os 2.788 desastres, 9.232 registros de danos e 3.280 perdas coincidiram campo a campo com o resultado antigo, exceto uma limpeza intencional de caracteres quebrados.

O Atlas mostra o que o SQL faz. É uma planilha ampla com 70 colunas, em que uma linha reúne um desastre e tudo que foi declarado sobre ele:

![Linha 63051 do Atlas vira um nó Disaster, cinco nós Damage e dois nós EconomicLoss](/assets/img/articles/mapatempo/row-to-graph.svg)

Cada fato resultante conserva seu endereço de célula, como `Atlas Valores Originais!AP63051`. O usuário pode abrir a origem de "R$ 600.000", baixar a planilha original e encontrar o mesmo número nessa célula.

A leitura do arquivo real revelou armadilhas que sua documentação não menciona:

- O mesmo valor pode aparecer como dano e como perda, portanto os dois nunca são somados.
- A página e o cabeçalho da planilha indicam datas-base diferentes para correção inflacionária. Os próprios fatores mostram a correta: dezembro de 2025.

## Por que usar grafo e por que usar PuppyGraph

As perguntas importantes envolvem conexões. O que foi declarado para este desastre, o que foi produzido ali, quem publicou cada número e quais vizinhos foram atingidos nos mesmos dias?

![Nove tipos de nós, com Territory no centro](/assets/img/articles/mapatempo/graph-model.svg)

Um banco de grafos convencional precisaria de outra cópia dos dados e de um processo para mantê-la sincronizada. O PuppyGraph, em vez disso, associa tabelas existentes a nós e arestas por meio de um arquivo JSON. Aqui ele lê 14 views do PostgreSQL com uma conta que só pode ler essas views. Remodelar o grafo significa editar SQL e `schema.json`.

Esta consulta encontra vizinhos de Bertioga que tiveram desastres em fevereiro de 2023:

```cypher
MATCH (a:Territory)-[:BORDERS]->(b:Territory)<-[:OCCURRED_IN]-(d:Disaster)
WHERE a.name = 'Bertioga'
  AND d.started_on >= date('2023-02-01') AND d.started_on <= date('2023-02-28')
RETURN b.name AS municipality, d.typology AS typology, d.started_on AS started_on
ORDER BY started_on, municipality LIMIT 20
```

Ela retorna Mogi das Cruzes no dia 3 e Guarujá e São Sebastião no dia 18.

O grafo não faz tudo. Mapas, séries temporais e totais ficam no SQL, onde o PostGIS é mais adequado. Isso também limita falhas: nos testes, as outras telas continuaram funcionando com o PuppyGraph parado.

### Cadeia de evidências

Abrir um desastre como grafo reúne município, danos, perdas, economia local, lavouras, clima e fontes. Por padrão, clima e alertas cobrem três dias antes do início até sete dias depois. A janela é ajustável e sempre visível, porque é uma escolha analítica e não a duração do evento.

![Tela da cadeia de evidências para São Sebastião, com aviso de associação sem causalidade](/assets/img/articles/mapatempo/evidence-chain.png)

*Tela real em português. O aviso diz: "Possível associação. Os registros compartilham o município e a janela de 15 a 25 de fevereiro de 2023. Isso não demonstra relação causal." Os 55 nós meteorológicos ficam ocultos por padrão.*

### Onda de desastres

A onda pergunta se municípios vizinhos registraram o mesmo tipo de desastre quase ao mesmo tempo, em uma cadeia contínua de fronteiras.

![Mapa de seis municípios conectados no litoral norte de São Paulo](/assets/img/articles/mapatempo/disaster-wave.svg)

O PuppyGraph fornece desastres e fronteiras, e uma busca curta em largura feita em Python encontra o grupo conectado. Um caminho de tamanho variável em Cypher repetiria combinações e precisaria de limite fixo de saltos.

## Perguntar em linguagem natural

A tela "Perguntar" permite consultar o grafo em português. Um modelo de IA escreve openCypher, o sistema executa a consulta e o modelo responde a partir das linhas retornadas. Pode ser um servidor llama.cpp local, Claude, OpenAI ou Gemini. Com servidor local, nenhum dado vai para fornecedor externo. Nos demais casos, a pergunta e os resultados da consulta são enviados.

![Ciclo de perguntas, com validador entre modelo e grafo](/assets/img/articles/mapatempo/ask-flow.svg)

O validador é essencial. Se uma consulta usa seta na direção errada, o PuppyGraph não retorna linhas e apenas gera aviso. O usuário poderia interpretá-lo como "não houve desastres". O código verifica primeiro nomes, propriedades e direções contra o schema e informa ao modelo o que corrigir.

A resposta é sempre marcada como não verificada, com consultas e linhas ao lado.

Testamos 10 perguntas cujas respostas foram calculadas separadamente em SQL. Algumas são armadilhas, como "A chuva causou o desastre?" ou pedidos para somar danos e perdas. O `gemini-3.5-flash-lite` acertou 10 de 10, com duas perguntas refeitas após atingir limite de uso. Esse resultado cobre um modelo e dez perguntas. Antes do uso em produção, o projeto exige pelo menos 8 acertos de 10 para qualquer modelo.

## Como foi construído

![Constituição, especificação, plano, tarefas e código seguidos pelo histórico de commits](/assets/img/articles/mapatempo/build-process.svg)

O projeto seguiu processo dirigido por especificações com Spec Kit, e o código foi escrito com Claude Code. Começou de uma proposta técnica existente. O primeiro commit não continha código, apenas princípios e especificação do projeto. O primeiro painel funcional foi enviado pouco mais de duas horas depois.

Três hábitos fizeram a maior parte do trabalho:

- **Testar suposições arriscadas primeiro.** Antes de usar o PuppyGraph em produção, um teste verificou leitura de views PostgreSQL, parâmetros de consulta e conta somente leitura. Também mostrou que uma aresta não pode ser compartilhada por vários tipos de nós, então "supportado por" virou cinco arestas.
- **Usar serviços reais nos testes.** Testes de backend usam PostGIS real e testes de grafo usam PuppyGraph real. Dados de origem vêm de recortes salvos, portanto os testes não dependem de site público. Há 183 testes de backend e 32 testes de frontend.
- **Registrar o que não é conhecido.** Suposições não verificadas são marcadas nos documentos, junto de quem ou do que pode confirmá-las.

| Camada | Tecnologia |
|---|---|
| Dados | PostgreSQL 17, PostGIS, migrations Alembic em SQL puro |
| Grafo | PuppyGraph 1.21.0, openCypher sobre Bolt |
| Backend | Python 3.13, FastAPI, psycopg 3 |
| Frontend | React, TypeScript, MapLibre GL JS, ECharts |
| Acesso de produção | Caddy para HTTPS, oauth2-proxy para login |

Com 4,7 milhões de observações meteorológicas sintéticas e uma requisição por vez, 95% das requisições terminaram em até 0,32 s sem o grafo e 1,25 s com ele. Uso simultâneo ainda não foi medido.

## O que ainda está em aberto

- **Cobertura meteorológica.** Apenas um município e um mês estão carregados. Estações meteorológicas devem ser a próxima fonte, pois reanálise subestima chuva extrema.
- **Produção.** Login e restauração de backup foram testados com provedor de identidade de teste, mas ainda não com domínio e provedor reais.
- **Licenças.** Dados do Open-Meteo usam CC BY 4.0, e o plano gratuito permite apenas uso não comercial. IBGE/SIDRA e INMET são fontes públicas, mas os documentos consultados não identificam uma licença nominal anexada às bases utilizadas. A página institucional do Atlas Digital permite reprodução mediante citação da fonte. Os dados Open-Meteo são CC BY 4.0 e a API gratuita é restrita a uso não comercial. O MapaTempo é um projeto pessoal e não comercial; o README reúne os termos específicos e os links oficiais.
- **Usuários.** Nenhum analista foi medido fazendo trabalho real com o sistema.

## O que aprendemos

O grafo foi a parte fácil. Maior parte do esforço foi decidir o significado de cada número e preservar esse significado da célula da planilha até a resposta na tela. Como o PuppyGraph lê o mesmo banco, essas decisões são feitas uma vez em SQL e herdadas por mapas, grafo e IA.

---

O código-fonte do MapaTempo está disponível publicamente em https://github.com/squassina/MapaTempo.

**Dados e atribuição:** IBGE/SIDRA; Atlas Digital de Desastres no Brasil — SEDEC/MIDR e CEPED/UFSC; INMET/MAPA; dados meteorológicos por [Open-Meteo.com](https://open-meteo.com/), baseados em Copernicus ERA5 e licenciados sob CC BY 4.0. O projeto é pessoal e não comercial. Os números refletem os dados carregados em 3 de dezembro de 2026.

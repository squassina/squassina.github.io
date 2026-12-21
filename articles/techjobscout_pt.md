---
layout: page
title: "TechJobScout: uma busca de vagas que mostra cada ponto da pontuação"
permalink: /articles/techjobscout/
lang: pt-BR
nav: false
description: "Como um rastreador de vagas lê quadros públicos, compara vagas com um currículo e mostra cada ponto da pontuação."
---

Buscar por "IA" em um site de empregos pode retornar diretor de assuntos públicos. As letras estão em "ass**ai**ntos". Também pode aparecer vaga encerrada há semanas ou uma "compatibilidade de 92%" sem explicação.

O TechJobScout começa pela outra ponta. Ele lê vagas diretamente nos quadros públicos publicados pelas empresas, compara cada vaga com seu currículo e mostra cada ponto da pontuação. Na próxima execução, informa o que é novo, o que fechou e o que voltou.

Este artigo explica como foi construído, como funciona a pontuação e como um script de linha de comando virou aplicativo web sem duplicar as regras.

## Versão curta

![Quadros públicos alimentam um núcleo de busca chamado pela linha de comando e por um worker que recebe execuções do PostgreSQL](/assets/img/articles/techjobscout/architecture.svg)

1. Você escolhe empresas. Cada uma é um quadro público em sistema como Greenhouse, Ashby ou Lever.
2. Um núcleo de busca em Python obtém os quadros, filtra vagas e calcula a pontuação.
3. A linha de comando chama esse núcleo e gera um relatório. O worker chama o mesmo núcleo para o aplicativo web.
4. Um modelo de IA pode revisar os melhores resultados. Isso é opcional; a classificação funciona sem ele.

O aplicativo web roda no computador do usuário com Docker Compose, para uma pessoa e sem login. Existe uma versão hospedada e somente para convidados, mas ela ainda não foi publicada.

## Partir da fonte

Muitas empresas publicam vagas em sistemas de recrutamento conhecidos como ATS. Esses sistemas oferecem endereços públicos que retornam as vagas como dados. Lê-las evita cópias, republicações e anúncios vencidos.

| Fonte | Onde funciona | Como foi verificada |
|---|---|---|
| Greenhouse, Ashby, Lever | Linha de comando, aplicativo local e versão hospedada | Execuções semanais com chamadas públicas |
| Workable, SmartRecruiters, Recruitee, Gupy | Linha de comando e aplicativo local | Exemplos de respostas salvos, não quadros reais |
| Workday | Não suportado | |

Esses sistemas não publicam uma lista de seus clientes. Alguém precisa conhecer quais empresas estão presentes. O projeto mantém um diretório com 172 quadros que responderam a uma verificação ao vivo em 28 de novembro de 2026. Uma primeira passagem naquele dia descartou 55 quadros que já não existiam. Agora, a verificação roda toda segunda-feira e cria um arquivo atualizado para revisão humana.

## Seu currículo vira consulta

A primeira versão comparava uma lista de palavras-chave. A lista descrevia uma pessoa de exemplo, então funcionava bem para ela e mal para todas as outras.

Agora, o currículo é a consulta. O código lê o currículo e cria um perfil pequeno: até 60 palavras e pares de palavras ponderados, títulos desejados, anos de experiência e nível de senioridade. Termos na seção de competências valem o dobro. Esta etapa não usa IA e não envia dados para fora.

Cada vaga recebe até cinco grupos de pontos:

| Fator | Pontos |
|---|---|
| Pontuação inicial | 25 |
| Senioridade: mesmo nível, uma acima, duas acima ou três acima | +25, +12, 0, −15 |
| Título coincide com um título desejado | até +15 |
| Parte do vocabulário do currículo encontrada na vaga | até +35 |
| Remoto ou América Latina, ou Estados Unidos | +15 ou +10 |

O total é limitado a 100. Veja uma vaga real classificada para um engenheiro de plataforma fictício:

![Pontuação 100 formada por 25 pontos iniciais, 25 de senioridade, 15 de título e 35 de vocabulário do currículo](/assets/img/articles/techjobscout/score.svg)

As palavras são comparadas por termo completo, então "IA" não coincide com "assuntos" ou "varejo". Os pesos são configurações: é possível discordar e alterá-los.

![Tela de vaga, com lista de anúncios e painel que explica por que uma vaga marcou 100](/assets/img/articles/techjobscout/job-detail.png)

*Tela real com candidato fictício. A seção "Por que marcou 100" mostra as mesmas quatro linhas do diagrama. O conselho abaixo cita a vaga e o currículo sem adicionar fatos.*

## Ausência não significa encerramento

Uma busca de vagas pode durar meses. A segunda execução importa mais que a primeira. A pergunta útil é o que mudou, e o erro perigoso é informar uma mudança que não aconteceu.

![Fluxo de decisão: falha ao carregar um quadro não altera vagas, e uma vaga só encerra quando seu quadro foi carregado sem ela](/assets/img/articles/techjobscout/listing-state.svg)

Se um quadro não carregar, suas vagas não são marcadas como encerradas. A falha fala da conexão e não dos empregos. Uma vaga que fecha e volta aparece como "reaberta", não como "nova", e conserva a data em que foi vista pela primeira vez.

O progresso do usuário fica separado. A situação da vaga é um fato sobre a empresa. A candidatura é um fato sobre o usuário. Ambos são armazenados separadamente, para que vaga encerrada mantenha seu estado e sua nota.

A decisão ocorre em uma função que não acessa banco de dados. Ela recebe vagas conhecidas e novos resultados e retorna um plano. Uma pequena classe grava esse plano no SQLite para a linha de comando; outra grava no PostgreSQL para o aplicativo web. Ambas seguem as mesmas regras porque existe apenas uma cópia delas.

## Onde a IA entra e onde não entra

Um modelo pode cumprir três funções: ler campos do currículo, criar exemplos de entrevistas a partir dele e revisar até 20 das melhores vagas. Na revisão, sua opinião de 0 a 100 é calculada junto da pontuação baseada em regras. A pontuação das regras permanece visível, e a combinação aparece em uma linha separada na explicação. Se a chamada falhar, prevalece a pontuação das regras.

Três limites se aplicam:

- **Consentimento primeiro.** O aplicativo web não envia nada ao provedor de IA até você concordar, e o consentimento vale apenas para esse provedor.
- **Fatos vêm do currículo.** Exemplos de entrevista são marcados como rascunhos. Quando o currículo não informa um resultado, o campo fica vazio para preenchimento.
- **Chaves ficam protegidas.** O aplicativo web criptografa chaves salvas e nunca as devolve ao navegador.

O aplicativo local também pode usar um modelo na máquina do usuário por llama.cpp, Ollama ou proxy LiteLLM. Nesse caso, o currículo não sai da máquina.

## Do script ao aplicativo web

O aplicativo web precisava continuar buscas depois que o usuário fechasse a página. A primeira solução usava Redis e uma biblioteca de filas. Uma revisão mostrou que a tabela de execuções já era uma fila: cada linha tinha responsável, estado e horário. O PostgreSQL pode distribuir linhas com segurança para um worker:

```sql
select id, user_id, options, attempts from public.scout_runs
where status = 'queued'
order by requested_at limit 1
for update skip locked
```

`skip locked` impede que dois workers assumam a mesma execução. Enquanto ela roda, o worker atualiza uma data. Se essa atualização parar por 15 minutos, a execução volta uma vez à fila e depois falha sem contar contra o limite mensal do usuário. Dois serviços hospedados foram retirados do plano antes de gerar qualquer cobrança.

O aplicativo local usa a mesma API, as mesmas telas e as mesmas regras de banco da versão hospedada, inclusive as regras que impedem um usuário de ler linhas de outro. O painel local antigo tinha cópia própria de muitos recursos. Foi removido depois que o novo aplicativo passou a substituí-lo.

## Como foi construído

O repositório tem 56 commits, de 6 a 30 de novembro de 2026. Claude é autor de 29 deles, feitos em branches incorporadas por pull requests.

Três hábitos foram decisivos:

- **Escrever o plano e corrigi-lo.** O arquivo do plano registra decisões, limites e lacunas. Quando o código avançou além dele, o plano foi comparado com o código, e essa revisão retirou Redis.
- **Definir cada termo.** Um glossário define cada palavra e lista alternativas a evitar. "State" pertence à vaga e "status" pertence à candidatura. "Rejected" significa que a empresa recusou; "declined" significa que você recusou.
- **Testar regras no local correto.** Regras de privacidade estão no PostgreSQL, então seus testes usam PostgreSQL real. Há 477 testes em Python e 13 no aplicativo web. Respostas dos quadros são exemplos salvos, então os testes não dependem de sites públicos.

| Camada | Tecnologia |
|---|---|
| Núcleo de busca e linha de comando | Python, com `requests` como única dependência obrigatória |
| API e worker | FastAPI, psycopg 3 |
| Dados | PostgreSQL 16 com segurança em nível de linha; SQLite na linha de comando |
| Aplicativo web | React, Vite e leitura de PDF no navegador |
| Login hospedado | Supabase Auth |

## O que ainda está em aberto

- **A pontuação é excessivamente generosa.** Neste artigo, classificamos três quadros reais para o engenheiro fictício, com currículo curto e sem filtro de localização. Entre 467 vagas, 347 passaram do limite padrão de 75 e 134 chegaram a 100. Uma vaga sênior de vendas marcou 91 porque senioridade, localização e vocabulário de produto bastaram sem título compatível. A explicação torna o problema visível, mas os pesos ainda precisam ser ajustados.
- **Pontos por localização presumem candidato no Brasil.** É possível filtrar qualquer lugar, mas as regiões que recebem pontos são fixas no código.
- **A qualidade da classificação não é medida.** Não existe conjunto de vagas avaliado por pessoas para comparar com a classificação. Até existir, qualquer mudança nos pesos é uma opinião.
- **Quatro fontes precisam de verificações ao vivo.** Workable, SmartRecruiters, Recruitee e Gupy foram testadas apenas com exemplos salvos.
- **A versão hospedada não está publicada.** Antes de convidar usuários, precisa ter orçamento, serviço de e-mail e backup testado.

## O que aprendemos

Obter vagas foi fácil. Em cerca de dois segundos, uma execução leu 467 vagas de três empresas. Uma segunda execução, momentos depois, informou que não havia vagas novas nem encerradas — resposta correta e mais difícil de garantir.

Mostrar a aritmética mudou a forma de avaliar a ferramenta. Um simples "100" pareceria sucesso. Com suas quatro linhas ao lado, passou a ser uma pergunta sobre os pesos.

---

**Experimentar:** [TechJobScout-lite](https://ricardo.squassina.ia.br/TechJobScout-lite/) é uma versão separada e menor que roda no navegador, com [código-fonte no GitHub](https://github.com/squassina/TechJobScout-lite). O repositório descrito aqui não é público nesta data.

**Dados:** vagas foram lidas nos quadros públicos da GitLab, Grafana Labs e 1Password em 3 de dezembro de 2026. O candidato é fictício. Este projeto não tem vínculo com essas empresas.

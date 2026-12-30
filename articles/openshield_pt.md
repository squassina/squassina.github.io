---
layout: page
title: "OpenShield: transformando alertas de rede dispersos em ações reversíveis"
permalink: /articles/openshield/
lang: pt-BR
nav: false
description: "Como um painel auto-hospedado agrupa alertas de rede em incidentes e aplica bloqueios temporários com prazo e reversão."
---

Uma câmera de garagem começa a abrir conexões por uma porta incomum na internet. O detector de intrusões vê essas conexões. Um feed de ameaças identifica o endereço remoto. O roteador pode bloquear a câmera. Em uma casa ou pequeno escritório, são três ferramentas com três telas, e ninguém acompanha todas.

O OpenShield conecta essas peças. É um painel auto-hospedado que coleta eventos das ferramentas de rede já usadas, reúne os relacionados em incidentes e pode aplicar bloqueio temporário no servidor DNS ou no roteador. Todo bloqueio tem prazo e forma de reversão.

Este artigo explica como foi construído, como um alerta vira incidente e o que existe entre um incidente e seu firewall.

## Versão curta

![Eventos passam das ferramentas de rede por adaptadores e correlacionador até incidentes, e um limite de política envia regras temporárias](/assets/img/articles/openshield/architecture.svg)

1. Adaptadores lêem cada ferramenta pela API existente, ou ferramentas enviam eventos ao OpenShield.
2. Um correlacionador com regras fixas agrupa eventos em incidentes e atribui pontuação.
3. Um modelo de IA pode explicar um incidente. Ele não pode agir.
4. Uma pessoa inicia uma ação, e um limitador de políticas decide até onde ela pode ir.

A interface React roda sobre um BFF local em Node.js/Express/TypeScript, com persistência SQLite. Um serviço separado de ingestão em Python/FastAPI também mantém persistência SQLite e se comunica por um contrato de API versionado. Docker Compose orquestra os dois serviços.

## Dezesseis modelos, três tipos de conexão

| Grupo | Ferramentas | O que o OpenShield pode fazer |
|---|---|---|
| DNS | Pi-hole v6, AdGuard Home, Technitium | Ler atividade, bloquear e desbloquear domínios |
| Roteador e firewall | OpenWrt, OPNsense | Ler estado, bloquear e desbloquear endereços |
| Detecção | Suricata, Zeek, Wazuh, CrowdSec | Receber alertas |
| Casa e monitoramento | Home Assistant, Uptime Kuma, Netdata | Ler estado |
| Outros | WireGuard, Nginx Proxy Manager, Ollama, qualquer endpoint JSON | Ler estado ou executar o modelo local |

A última coluna importa. Uma lista longa de integrações pode sugerir que tudo está igualmente conectado, mas não está. Apenas os dois primeiros grupos podem alterar a rede. Suricata e Zeek escrevem arquivos de log, então precisam de um pequeno encaminhador que envie seus alertas ao OpenShield.

Um roteador OpenWrt comum pode ser lido pela interface web sem agente adicional. O bloqueio exige mais uma etapa: permitir que a conta do OpenShield execute o comando de firewall.

Cada integração é simulada ou real, e cada evento e ação carrega essa indicação. É possível carregar uma rede demonstrativa e testar todas as telas sem possuir essas ferramentas. Um bloqueio simulado é identificado como simulado.

## Do alerta ao incidente

Cada ferramenta descreve o mesmo dispositivo de forma diferente. Portanto, cada evento é convertido primeiro para um formato único. Depois, três regras se aplicam:

- **Fontes desconhecidas são recusadas.** Um evento precisa nomear uma integração já registrada. Qualquer outra origem gera erro e entrada no registro de auditoria.
- **Repetições não contam duas vezes.** Um ID já armazenado é respondido como duplicado.
- **Eventos relacionados se juntam.** Um evento de dispositivo que já tem incidente aberto é associado a ele, e a pontuação aumenta. Eventos de baixa severidade são armazenados, mas normalmente não criam incidentes.

![Um alerta do Suricata abre incidente com pontuação 78, registro do Zeek aumenta para 84 e repetição não muda a pontuação](/assets/img/articles/openshield/correlation.svg)

A pontuação é aritmética simples. Um evento de alta severidade abre incidente com 78 pontos; eventos posteriores somam 6, 12 ou 20 pontos conforme a severidade, até o limite de 99. Qualquer pessoa pode entender por que um incidente mostra 84. A pontuação organiza sua atenção. Não é probabilidade de ataque.

## Onde a IA entra e onde não entra

Quando um modelo participa, o incidente já existe. O modelo recebe as evidências e retorna três listas separadas: fatos observados, hipóteses e passos recomendados.

O padrão é um modelo na própria rede, via Ollama. Gemini está disponível como segunda opinião, mas fica desligado até alguém ativá-lo. Antes de qualquer dado ser enviado ao Gemini, o código substitui endereços IPv4 privados, endereços MAC, nomes do dispositivo afetado e qualquer conteúdo parecido com senha ou token. Endereços públicos e nomes de domínio permanecem, pois são evidências.

Há outro risco: a própria evidência. Um atacante pode escolher um nome de domínio, e esse nome pode conter texto escrito para um modelo de IA. Por isso, o evidencial é marcado como dado não confiável no prompt. Isso ajuda, mas a proteção mais forte está na estrutura. A resposta do modelo é texto na tela, e nenhum caminho do código a transforma em regra de firewall.

## Todo bloqueio tem fim

Bloquear o dispositivo errado também é um incidente. Se a impressora do escritório desaparecer da rede, as pessoas desligarão a ferramenta em vez de ligar novamente. Por isso, a questão de projeto foi tornar o bloqueio fácil de desfazer.

![Uma ação passa pelo teto de autonomia, vira simulação, regra temporária ou pedido de aprovação e termina por prazo, reversão ou parada de emergência](/assets/img/articles/openshield/action-lifecycle.svg)

Quatro níveis descrevem quanto é permitido:

| Nível | O que acontece quando uma pessoa inicia uma ação |
|---|---|
| L0, Observar | A ação é simulada e registrada. Este é o padrão |
| L1, Baixo impacto | Um bloqueio DNS é aplicado com prazo |
| L2, Contenção limitada | Um bloqueio de firewall é aplicado com prazo |
| L3, Aprovação humana | Nada é aplicado até administrador aprovar |

Cada política tem seu próprio nível, e todo o sistema tem um teto. O nível mais baixo prevalece. Com o teto em L0, todas as políticas são apenas uma simulação.

![Tela de políticas, com quatro níveis de autonomia, simulador de execução e três políticas](/assets/img/articles/openshield/policies.png)

*Tela real com rede demonstrativa. Os dados de demonstração e os nomes das políticas estão em português. A execução à esquerda está marcada como "Simulada (sem gateway ativo)".*

A parada de emergência fica sempre no canto superior. Ela encerra todas as ações ativas, coloca o teto em L0 e recusa novas ações até alguém liberá-las. Liberar não restaura o nível anterior.

### Como um bloqueio aparece no roteador

No OpenWrt, o OpenShield cria sua própria tabela de firewall e nunca altera a tabela do roteador. Para a câmera da garagem, a regra equivale a:

```
nft add rule inet openshield forward ip saddr 192.168.10.44 counter drop comment "openshield_act-a10ba610"
```

O comentário contém o ID da ação. Depois de adicionar a regra, o código lista a tabela e procura esse comentário. Se não encontrar a regra, a ação falha em vez de informar sucesso. Para desfazer, o mesmo comentário encontra e remove exatamente essa regra.

Por padrão, essas regras ficam na memória do roteador e desaparecem após reinicialização. Na próxima sincronização, o OpenShield percebe que a regra sumiu e a adiciona novamente se ainda houver tempo.

## Como foi construído

O projeto começou em um scaffold do Google AI Studio e cresceu em passos pequenos: 38 commits entre 13 e 17 de novembro de 2026. A ordem mostra as prioridades. Notificações, idiomas e mapa de rede vieram primeiro. Depois vieram regras reais de firewall e, em seguida, login, funções e primeiros testes automatizados.

Essa ordem deixou um documento útil. O [roteiro](https://github.com/squassina/OpenShield/blob/master/PLAN.md) lista fraquezas encontradas após a primeira integração real: ausência de testes, funções apenas simuladas, regras perdidas ao reiniciar o roteador e apenas o primeiro gateway recebendo bloqueio. O próximo commit resolveu os quatro itens, embora o arquivo ainda os liste como pendentes.

A validação inclui testes automatizados e verificações de integração com OpenWrt 25.12.6 em máquina virtual descartável, Pi-hole FTL 6.9 e AdGuard Home em contêineres. Esses testes cobrem os ambientes indicados; não equivalem a uma certificação de roteadores físicos ou de tráfego em redes de produção.

| Camada | Tecnologia |
|---|---|
| Interface e BFF | React 19, Vite, Node.js 22, Express, TypeScript |
| Serviço de ingestão | Python, FastAPI, contrato de API versionado |
| Persistência | SQLite WAL no BFF e SQLite no serviço de ingestão |
| Integrações | OpenWrt LuCI/ubus, Pi-hole, AdGuard Home e adaptadores adicionais |
| IA | Ollama na rede local, Gemini opcional |

## Validação e limites operacionais

A integração OpenWrt foi verificada com OpenWrt 25.12.6 em uma máquina virtual, com e sem persistência UCI. As integrações DNS foram exercitadas com Pi-hole FTL 6.9 e AdGuard Home v1.0.1 em contêineres. No AdGuard Home, a propagação de uma alteração levou até dois segundos nas respostas DNS.

Esses resultados demonstram os cenários de teste documentados, mas não equivalem a validação em roteadores físicos ou enforcement de tráfego real em uma rede de produção. OPNsense real também não faz parte da validação descrita.

O produto é direcionado a redes residenciais e pequenos escritórios. O Node fica restrito ao host por padrão; não deve ser exposto diretamente à Internet. No perfil residencial, a autenticação administrativa é opcional e não há contas de usuário, isolamento multi-tenant ou RBAC empresarial. O uso em ambientes corporativos exige controles de acesso, ACLs e validação operacional apropriados.

## O que aprendemos

Conectar ferramentas foi, em grande parte, trabalho paciente com suas APIs. A parte difícil foi decidir o que o sistema poderia fazer sozinho. A resposta virou limites: teto, cronômetro, reversão e botão de parada. Esses limites são código simples com regras fixas, então podem ser lidos e testados. Os pontos acima foram encontrados assim: executando o código e comparando-o com a promessa da tela.

---

**Experimentar:** abra a [demonstração](https://ricardo.squassina.ia.br/OpenShield/), somente leitura e com dados fictícios. Para instalar, siga o [manual em português](https://github.com/squassina/OpenShield/blob/master/docs/MANUAL.md) e comece pela rede demonstrativa em Configurações. **Aprofundar:** [adaptador de firewall](https://github.com/squassina/OpenShield/blob/master/server/adapters/firewallAdapter.ts), [correlacionador](https://github.com/squassina/OpenShield/blob/master/server/correlator.ts) e [roteiro](https://github.com/squassina/OpenShield/blob/master/PLAN.md).

**Dados:** dispositivos, endereços e incidentes são dados demonstrativos. Este artigo reflete o repositório e os testes documentados, revisados em 13 de dezembro de 2026.

# Design Docs com IA: Sistema de Webhooks de Notificação de Pedidos

Pacote de design docs (PRD, RFC, ADRs, FDD e tracker de rastreabilidade) produzido com IA a partir da transcrição de uma reunião técnica e do código de um Order Management System. O enunciado original do desafio está em [docs/ENUNCIADO.md](docs/ENUNCIADO.md), e os critérios de aceite em [docs/REQUISITOS.MD](docs/REQUISITOS.MD).

## Sobre o desafio

Uma empresa que opera um Order Management System (OMS) em Node.js, TypeScript, Prisma e MySQL decidiu, numa reunião de cerca de 55 minutos, construir um sistema de webhooks para notificar clientes B2B quando o status dos seus pedidos muda. Nada foi registrado além da transcrição da call. A tarefa foi transformar essa transcrição e o código existente num pacote de documentação acionável, em que cada documento opera numa altura diferente: o PRD diz por que e o quê, o RFC propõe a arquitetura para revisão, os ADRs registram cada decisão, o FDD detalha como construir e o tracker liga cada item à sua origem.

A restrição central é que nada pode ser inventado: todo requisito, decisão ou restrição precisa ser rastreável a uma fala da transcrição ou a um arquivo do código. Por isso o trabalho foi menos "pedir documentos à IA" e mais conduzir a IA, revisar o que ela entregava contra as fontes e corrigir até cada afirmação ter origem.

## Ferramentas de IA utilizadas

- **Claude Code (CLI):** ferramenta principal, usada para ler o código e a transcrição, gerar e revisar os documentos, rodar verificações e operar o git. Os commits registram os modelos usados: Claude Sonnet 5 na criação da primeira skill e Claude Opus 5.5 do PRD em diante.
- **Skills de projeto do Claude Code**, criadas durante o desafio em `.claude/skills/`, uma por documento: `gerar-prd`, `gerar-adr`, `gerar-rfc`, `gerar-fdd` e `gerar-tracker`. Cada uma traz o esqueleto do documento, as regras de rastreabilidade e um checklist com os critérios de aceite. A `gerar-tracker` inclui um script de verificação em Python. A skill `skill-creator` foi usada para desenhar a primeira delas.
- **Skill `conventional-commit`**, instalada a partir do repositório `github/awesome-copilot` com `npx skills add`, usada para padronizar as mensagens de commit.
- **Prompts e modelos do curso:** o prompt de entrevista de PRD (`docs/exemplos/PRD/prompt-gerar-prd.md`) foi a base da skill `gerar-prd`, e o FDD de exemplo do Rate Limiter (`docs/exemplos/FDD/`) definiu a estrutura de seções do FDD.

## Workflow adotado

1. **Contexto e requisitos.** Registrei o enunciado em `docs/REQUISITOS.MD` e pedi ao Claude Code que transformasse o prompt de PRD do curso numa skill, fazendo perguntas em vez de assumir. Depois pedi uma verificação da skill contra os requisitos, o que levou a ajustes antes do primeiro uso.
2. **PRD primeiro.** Diferente da ordem sugerida no enunciado, comecei pelo PRD, porque a primeira skill era a de PRD. Ele foi gerado da transcrição e depois revisado contra o código, que resolveu ou eliminou as hipóteses.
3. **ADRs, depois RFC.** Para o RFC poder linkar decisões reais, fiz os 8 ADRs antes, cada um com tabela de rastreabilidade. O RFC consolidou a proposta, as alternativas descartadas e as questões em aberto, linkando os ADRs.
4. **FDD.** Gerado sobre ADRs, RFC, PRD e código, com cada detalhe classificado em três níveis: origem na reunião, derivado do código ou proposta do FDD.
5. **Tracker.** Montado por último, varrendo os documentos prontos e validado por script.
6. **README.**

Como organizei a interação com a IA:

- **Uma skill por documento.** Antes de cada documento a IA levantava as decisões que eram minhas (formato, autoria, quantidade de ADRs, como tratar pontos sem definição) e me perguntava. Só depois escrevia.
- **Checklist antes de entregar.** Cada documento passava pelos critérios de aceite, verificados por script sempre que possível: seções, contagens, falas da transcrição, caminhos de código e links.
- **Uma branch e uma PR por documento.** Eu validava cada PR antes do merge na `main`. Como o repositório é um fork, as PRs foram abertas contra a `main` do próprio fork.
- **Commits** no padrão Conventional Commits.

## Prompts customizados

Pedidos que escrevi e que mudaram o rumo do trabalho:

```text
Voce como especialista em claude code deve direcionar a criação de uma skill para gerar PRDs. Utilize o prompt que já foi criado como base, ele está no diretório /docs/PRD/prompt-gerar-prd.md. Se voce tiver duvidas nao assuma nada, faça perguntas
```

```text
voce agora deve ler o requisitos.md e ver se a skill gerar-prd está de acordo com os requisitos esperados
```

```text
voce deve ler o codigo fonte para esclarecer as hipoteses
```

```text
gostaria de saber a razao pelas quais voce sugeriu estas modificacoes. Voce modificou os objetivos, me parece que os objetivos estavam mais claros quando voce tinha considerado somente a transcricao
```

```text
agora gostaria de fazer o proximo documento RFC.md.
Se voce tiver duvidas me pergunte tudo
```

Trechos das skills que adaptam o prompt do curso ao desafio. A regra central da skill `gerar-adr`:

```markdown
## Regra central: nada sem origem

Cada afirmação de um ADR precisa ter origem identificável: uma fala da
transcrição (`[hh:mm] Nome`) ou um arquivo do código (`src/...`,
`prisma/...`). Isso importa porque os ADRs alimentam o tracker de
rastreabilidade e porque uma decisão inventada é pior que uma decisão
ausente.

- Não invente números, nomes de código de erro, alternativas ou
  justificativas que ninguém disse.
- O que a reunião deixou sem definir vira um ponto em aberto explícito no
  ADR, nunca um detalhe preenchido por você.
```

Os três níveis de rastreabilidade da skill `gerar-fdd`, criados para um FDD acionável sem esconder o que foi proposto:

```markdown
1. **Origem na reunião:** cite `[hh:mm] Nome` no texto.
2. **Derivado do código:** siga o padrão que o código já usa (status HTTP das
   classes de erro, formato de paginação, tipo dos ids, nomes no Prisma,
   scripts do `package.json`) e cite o arquivo.
3. **Sem origem:** escreva o detalhe, mas marque com *(proposta do FDD)*,
   para a revisão validar. Explique a marcação no início do documento.
```

A checagem condicional acrescentada à skill `gerar-prd` depois da verificação contra os requisitos:

```markdown
## Checagens mínimas quando o PRD vem de uma transcrição de reunião

- Pelo menos 8 requisitos funcionais distintos extraídos da transcrição.
- Pelo menos 2 itens na seção "Fora de escopo" explicitamente descartados
  ou adiados durante a reunião (não apenas inferidos).
- Pelo menos 2 riscos na seção "Riscos e mitigação".
```

## Iterações e ajustes

Foram 9 iterações principais até o resultado final:

1. **Skill de PRD desalinhada com os requisitos.** A primeira versão da `gerar-prd` juntava "Problema e motivação" e "Público-alvo e cenários de uso" numa seção só, e não garantia os mínimos de 8 requisitos funcionais, 2 riscos e 2 itens fora de escopo. Separei as seções e acrescentei a checagem condicional de volume.
2. **PRD cheio de hipóteses.** A primeira versão do PRD marcava como hipótese o nome do produto, uma disponibilidade de 99,9% e códigos de erro inventados. Pedi que a IA lesse o código: o nome veio do enunciado e do `package.json`, os erros reaproveitados vieram das classes existentes, e o que não tinha origem saiu. A leitura também revelou fatos que a reunião não cobria:
   - a criação do pedido não dispara webhook;
   - o JWT não liga usuário a cliente;
   - o logger não oculta campos de secret;
   - o validate middleware converteria `WEBHOOK_INVALID_URL` em `VALIDATION_ERROR`.
3. **Objetivos trocados por parâmetros técnicos.** Ao limpar as hipóteses, a IA removeu o objetivo de eliminar o polling, que estava sem meta numérica, e colocou no lugar a janela de retry e a garantia de não perder eventos, que são detalhes de implementação. Questionei, e os objetivos de negócio voltaram com metas tiradas da fala dos clientes.
4. **Checklist do PRD.** A verificação apontou caminhos de arquivos novos (`src/worker.ts`, `src/modules/webhooks`) sem indicação de que ainda não existem, e uma mitigação de risco sem origem. Marquei os arquivos como "(a criar)" e ancorei a mitigação na transcrição.
5. **ADRs.** O script de checklist encontrou uma menção a arquivo novo sem marcação. Escrever as decisões revelou 5 pontos que a reunião não fechou, como o retry que pode inverter a ordem de entrega mesmo com um único worker. Eles viraram pontos em aberto, não decisões.
6. **RFC.** Separei as questões em aberto levantadas na reunião das encontradas na análise, para não atribuir à reunião o que ela não discutiu, e tirei uma tabela que repetia as decisões, para caber em 2 a 4 páginas.
7. **FDD.** Escolhi deixar os pontos em aberto sem decisão e não trazer dependências novas para métricas e tracing. A revisão encontrou um conflito criado pela própria IA, um código de erro novo que contradizia o PRD, alinhado em seguida. Citações em intervalo, como "[09:31] a [09:33]", também foram corrigidas.
8. **Tracker.** O script validou formato, falas e porcentagens, mas não sabe se a fala citada sustenta o item. A revisão manual encontrou 3 linhas apontando para falas reais, mas erradas. Os números de cobertura, estimados na primeira versão, foram recalculados.
9. **Revisão final contra os critérios de aceite.** Uma revisão do pacote inteiro contra o `docs/REQUISITOS.MD` encontrou pontos que uma avaliação literal poderia reprovar: só um endpoint do FDD tinha exemplo de request e de response, e quatro títulos do PRD não tinham o nome exigido. Encontrou também referências desatualizadas, como o RFC dizendo que o FDD estava "em elaboração" e ADRs dizendo que "o FDD precisa fechar" pontos que o FDD deixou em aberto de propósito, e uma regra de URL que divergia entre PRD e FDD e se afastava da fala da Sofia ("é só uma validação no schema Zod"). Os exemplos foram completados, os títulos renomeados e as referências apontadas para a seção 14 do FDD.

Ficaram registrados como pendentes, para a revisão do time, os 8 pontos em aberto do FDD e os 28 itens sem origem listados no tracker, quase todos propostas do FDD.

## Como navegar a entrega

Ordem sugerida de leitura:

1. [docs/PRD.md](docs/PRD.md): problema, público, escopo, requisitos e métricas.
2. [docs/RFC.md](docs/RFC.md): proposta técnica, alternativas descartadas e questões em aberto.
3. [docs/adrs/](docs/adrs/README.md): as 8 decisões de arquitetura, uma por arquivo.
4. [docs/FDD.md](docs/FDD.md): fluxos, contratos, erros, resiliência, observabilidade e integração com o código.
5. [docs/TRACKER.md](docs/TRACKER.md): origem de cada item na transcrição ou no código.

Apoio:

- [TRANSCRICAO.md](TRANSCRICAO.md): a reunião, fonte primária.
- [docs/REQUISITOS.MD](docs/REQUISITOS.MD) e [docs/ENUNCIADO.md](docs/ENUNCIADO.md): critérios de aceite e enunciado original.
- `.claude/skills/`: as skills que geraram cada documento (`gerar-prd`, `gerar-adr`, `gerar-rfc`, `gerar-fdd`, `gerar-tracker`) e a verificação do tracker em `gerar-tracker/scripts/verificar_tracker.py`, que roda com `python3 -I .claude/skills/gerar-tracker/scripts/verificar_tracker.py` a partir da raiz.
- [docs/exemplos/](docs/exemplos/): prompts e modelos do curso usados como base.

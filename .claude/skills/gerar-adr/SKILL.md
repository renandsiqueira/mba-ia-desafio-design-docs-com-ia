---
name: gerar-adr
description: Gera ADRs (Architecture Decision Records) em português no formato MADR a partir de uma transcrição de reunião e do código-fonte, com rastreabilidade de cada afirmação até a fala ([hh:mm] Nome) ou o arquivo de código de origem. Use esta skill sempre que o usuário pedir para "criar/gerar ADRs", "registrar as decisões de arquitetura", "documentar as decisões da reunião" ou transformar decisões técnicas discutidas em registros formais, mesmo sem dizer "ADR". Dispara via /gerar-adr. Aceita contexto=<transcrição>, decisoes=<lista> e saida=<pasta>, salvando em docs/adrs/ por padrão.
---

# Gerar ADRs

Transforme decisões técnicas já tomadas numa reunião em ADRs, um arquivo por
decisão. Um ADR responde "por que decidimos exatamente assim?": registra o
contexto que forçou a decisão, o que foi decidido, o que foi descartado e o
que a decisão custa. Ele não detalha implementação (isso é papel do FDD) nem
abre a proposta para revisão (isso é papel do RFC).

## Argumentos de entrada

Opcionais, em qualquer ordem, no formato `chave=valor`:

- `contexto=<caminho>`: transcrição ou notas de reunião. Default:
  `TRANSCRICAO.md`, se existir.
- `decisoes=<lista>`: decisões a registrar, separadas por `;`. Sem esse
  argumento, identifique as decisões na transcrição e proponha a lista ao
  usuário antes de escrever.
- `saida=<pasta>`: pasta dos ADRs. Default: `docs/adrs/`.

## Regra central: nada sem origem

Cada afirmação de um ADR precisa ter origem identificável: uma fala da
transcrição (`[hh:mm] Nome`) ou um arquivo do código (`src/...`,
`prisma/...`). Isso importa porque os ADRs alimentam o tracker de
rastreabilidade e porque uma decisão inventada é pior que uma decisão
ausente.

- Não invente números, nomes de código de erro, alternativas ou
  justificativas que ninguém disse.
- Consequências podem ser derivadas por raciocínio a partir de fatos com
  origem (ex: "HMAC exige guardar a secret em claro, diferente do
  passwordHash"). Deixe claro que é uma consequência analisada, não uma fala.
- O que a reunião deixou sem definir vira um ponto em aberto explícito no
  ADR, nunca um detalhe preenchido por você.
- Prefira alternativas que foram realmente discutidas. Se nenhuma foi,
  registre uma alternativa plausível e marque "(não discutida na reunião)".

## Processo

1. Leia a transcrição inteira e os arquivos de código que a reunião cita ou
   que a decisão afeta. Leia o código de fato, não suponha estrutura.
2. Separe o que foi decidido do que foi descartado, adiado ou deixado em
   aberto. Só decisões fechadas viram ADR com status "Aceito".
3. Se o usuário não passou `decisoes=`, proponha a lista de ADRs (título e
   timestamps de origem) e peça confirmação antes de escrever.
4. Numere a partir do próximo `ADR-NNN` livre na pasta de saída.
5. Escreva cada ADR seguindo `references/esqueleto-adr.md`.
6. Verifique cada ADR e o conjunto com `references/checklist-adr.md`. Se
   algo falhar, corrija antes de entregar.
7. Atualize o índice em `<saida>/README.md`, se existir, com a lista de ADRs.
8. Ao final, informe ao usuário os arquivos criados e liste os pontos em
   aberto encontrados, porque eles alimentam a seção de questões em aberto do
   RFC.

## Nomeação

`ADR-NNN-titulo-em-kebab-case.md`: três dígitos, título curto em minúsculas,
sem acentos, palavras separadas por hífen (ex: `ADR-001-outbox-no-mysql.md`).

## Estilo

- Português simples e direto, sem travessões do tipo "—".
- Um ADR por decisão; decisões acopladas se referenciam por link relativo.
- Seções obrigatórias com exatamente estes títulos: Status, Contexto,
  Decisão, Alternativas Consideradas, Consequências.

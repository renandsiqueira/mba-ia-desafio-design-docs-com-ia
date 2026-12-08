---
name: gerar-rfc
description: Gera um RFC (Request for Comments) em português com a proposta técnica de uma feature, pronto para revisão do time, a partir da transcrição da reunião, dos ADRs e do código-fonte. O RFC fica no nível de arquitetura (abordagem, alternativas descartadas, questões em aberto, impacto e riscos) e linka os ADRs, sem descer ao detalhe de implementação do FDD. Use esta skill sempre que o usuário pedir para "criar/gerar o RFC", "escrever a proposta técnica", "submeter a solução para revisão do time" ou consolidar decisões de arquitetura num documento de revisão, mesmo sem dizer "RFC". Dispara via /gerar-rfc. Aceita contexto=, adrs=, prd=, autor=, revisores= e saida=, salvando em docs/RFC.md por padrão.
---

# Gerar RFC

Produza um RFC que responde "o que propomos e por quê, e o que ainda está em
aberto". Ele é submetido ao time para revisão, por isso é curto (2 a 4
páginas) e fala em decisão, não em implementação. Cada documento do pacote
opera numa altura diferente: o PRD diz por que e o quê, cada ADR registra
uma decisão isolada, o FDD detalha como construir. O RFC costura a proposta
e aponta para os ADRs em vez de repeti-los.

## Argumentos de entrada

Opcionais, em qualquer ordem, no formato `chave=valor`:

- `contexto=<caminho>`: transcrição da reunião. Default: `TRANSCRICAO.md`.
- `adrs=<pasta>`: pasta dos ADRs. Default: `docs/adrs/`.
- `prd=<caminho>`: PRD da feature, usado para contexto e problema.
  Default: `docs/PRD.md`, se existir.
- `autor=<nome>`: autor do RFC. Se ausente, pergunte ao usuário.
- `revisores=<lista>`: revisores, separados por `;`. Se ausente, use os
  participantes da reunião, exceto o autor.
- `saida=<caminho>`: arquivo de saída. Default: `docs/RFC.md`.

## Regras

- **Nada sem origem.** Toda afirmação vem da transcrição (cite `[hh:mm]
  Nome` no próprio texto), do código (cite o caminho) ou de um ADR (link).
  Não invente números, alternativas ou riscos.
- **Altura de arquitetura.** Nada de payloads completos, schemas de
  tabela, listas de campos, contratos de endpoint ou códigos de erro: isso
  é do FDD. Se um parágrafo descreve como codar, corte ou aponte para o FDD.
- **Não duplique os ADRs.** Resuma cada decisão em uma ou duas frases e
  linke o ADR com o raciocínio completo.
- **Alternativas consideradas** são só as que foram realmente discutidas e
  descartadas na reunião, cada uma com o trade-off que levou ao descarte.
- **Questões em aberto** são, primeiro, os pontos levantados na reunião e
  não decididos ou adiados. Pontos que a reunião nem levantou, mas que a
  análise dos ADRs ou do código revelou, entram numa subseção separada e
  identificada como tal, para não serem confundidos com o que foi discutido.
- Português simples e direto, sem travessões do tipo "—".

## Processo

1. Leia a transcrição inteira, todos os ADRs da pasta (incluindo os pontos
   em aberto de cada um), o PRD e os arquivos de código que os ADRs citam.
2. Separe: decisões fechadas (já estão nos ADRs), alternativas descartadas
   na reunião, pontos adiados ou deixados em aberto na reunião, e pontos em
   aberto encontrados nos ADRs.
3. Escreva o RFC seguindo `references/esqueleto-rfc.md`.
4. Verifique com `references/checklist-rfc.md` e corrija o que falhar.
5. Salve no caminho de saída e informe ao usuário o arquivo gerado e o
   resultado do checklist.

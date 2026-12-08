---
name: gerar-tracker
description: Gera o tracker de rastreabilidade (docs/TRACKER.md) do pacote de design docs, uma tabela que liga cada requisito, decisão, restrição, alternativa, contrato e risco dos documentos à sua origem na transcrição ([hh:mm] Nome) ou no código (caminho do arquivo), e valida o resultado com um script. Use esta skill sempre que o usuário pedir para "criar/gerar/atualizar o tracker", "montar a rastreabilidade", "verificar de onde veio cada item" ou checar a documentação contra alucinações, mesmo sem dizer "tracker". Dispara via /gerar-tracker. Aceita contexto=, docs= e saida=, salvando em docs/TRACKER.md por padrão.
---

# Gerar tracker de rastreabilidade

O tracker é a defesa do pacote contra itens inventados: cada linha diz de
onde veio um item de um documento. Se um item não tem origem na transcrição
nem no código, ele não pode entrar na tabela com uma origem forçada; ele vai
para uma nota de itens sem origem, onde fica visível para revisão.

## Argumentos de entrada

Opcionais, no formato `chave=valor`:

- `contexto=<caminho>`: transcrição. Default: `TRANSCRICAO.md`.
- `docs=<lista>`: documentos a rastrear, separados por `;`. Default:
  `docs/PRD.md`, `docs/RFC.md`, `docs/FDD.md` e todos os
  `docs/adrs/ADR-*.md`.
- `saida=<caminho>`: arquivo de saída. Default: `docs/TRACKER.md`.

## Formato obrigatório

Uma única tabela com exatamente estas colunas:

| ID | Documento | Tipo | Conteúdo (resumo) | Fonte | Localização |

- **ID:** único, `<DOC>-<TIPO>-<NN>`, por exemplo `PRD-FR-01`,
  `RFC-ALT-02`, `FDD-CONTRATO-03`. Para ADRs, o próprio número na decisão
  (`ADR-002`) e sufixos para os demais itens (`ADR-002-ALT-01`).
- **Documento:** caminho do arquivo onde o item aparece.
- **Tipo:** Requisito Funcional, Requisito Não Funcional, Decisão,
  Alternativa Descartada, Restrição, Trade-off, Risco, Questão em Aberto,
  Contrato, Erro, Integração, Objetivo, Fora de Escopo, Dependência,
  Critério de Aceite, entre outros.
- **Fonte:** só `TRANSCRICAO` ou `CODIGO`.
- **Localização:** para `TRANSCRICAO`, exatamente `[hh:mm] Nome`, com uma
  fala real daquele falante naquele minuto; para `CODIGO`, o caminho de um
  arquivo que existe.

## Regras

- Uma linha por item. Quando o item tem várias origens, use a fala que o
  decidiu ou o arquivo que o determina.
- Prefira a transcrição quando a reunião e o código dizem a mesma coisa:
  o critério exige que pelo menos 70% das linhas venham da transcrição.
- Itens marcados como proposta nos documentos (ex: *(proposta do FDD)*) e
  qualquer item sem origem verificável ficam fora da tabela, listados na
  seção "Itens sem origem" abaixo dela, com o documento e o motivo.
- Não altere os outros documentos. Se encontrar item sem origem que não
  esteja marcado como proposta, aponte ao usuário.

## Processo

1. Leia a transcrição e cada documento rastreado.
2. Faça o inventário dos itens identificáveis de cada documento: objetivos,
   requisitos, restrições, decisões, alternativas, questões em aberto,
   riscos, dependências, contratos, erros, integrações e critérios.
3. Para cada item, encontre a origem e confirme: a fala existe com aquele
   falante e aquele minuto, ou o arquivo existe.
4. Escreva o tracker com a tabela, a seção "Itens sem origem" e uma seção
   "Cobertura" com os números do inventário.
5. Rode `python3 -I .claude/skills/gerar-tracker/scripts/verificar_tracker.py`
   e corrija tudo o que ele apontar.
6. Informe ao usuário os números finais e os itens sem origem.

## Critérios que o script verifica

- Colunas e formato da tabela; IDs únicos.
- Documento existe; Fonte só `TRANSCRICAO` ou `CODIGO`.
- Todo `[hh:mm] Nome` existe na transcrição; todo caminho de `CODIGO`
  existe.
- Pelo menos 70% das linhas com Fonte `TRANSCRICAO`.
- Pelo menos 5 linhas com Fonte `CODIGO`.
- Cobertura estrutural: requisitos funcionais do PRD, alternativas e
  questões em aberto do RFC, cada ADR, e endpoints e códigos de erro do
  FDD têm linha correspondente.

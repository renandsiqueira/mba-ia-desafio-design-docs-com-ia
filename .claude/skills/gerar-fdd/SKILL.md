---
name: gerar-fdd
description: Gera um FDD (Feature Design Document) em português, acionável o bastante para um desenvolvedor começar a codar, a partir da transcrição da reunião, dos ADRs, do RFC e do código-fonte existente. Cobre fluxos detalhados, contratos públicos com exemplos, matriz de erros, resiliência, observabilidade e a integração arquivo por arquivo com o sistema existente, marcando como proposta tudo o que não tem origem. Use esta skill sempre que o usuário pedir para "criar/gerar o FDD", "detalhar como implementar a feature", "escrever o design de implementação" ou "especificar contratos e fluxos", mesmo sem dizer "FDD". Dispara via /gerar-fdd. Aceita contexto=, adrs=, rfc=, prd=, prefixo_erro= e saida=, salvando em docs/FDD.md por padrão.
---

# Gerar FDD

O FDD responde "como construir, em detalhe". É o documento mais técnico do
pacote: o PRD diz por que e o quê, o RFC propõe a arquitetura, os ADRs
registram cada decisão, e o FDD transforma tudo isso em fluxos, contratos,
erros e pontos de integração concretos. Quem lê o FDD deve conseguir abrir o
editor e começar a implementar.

## Argumentos de entrada

Opcionais, em qualquer ordem, no formato `chave=valor`:

- `contexto=<caminho>`: transcrição da reunião. Default: `TRANSCRICAO.md`.
- `adrs=<pasta>`: pasta dos ADRs. Default: `docs/adrs/`.
- `rfc=<caminho>`: RFC da feature. Default: `docs/RFC.md`.
- `prd=<caminho>`: PRD da feature. Default: `docs/PRD.md`.
- `prefixo_erro=<PREFIXO_>`: prefixo dos códigos de erro da feature. Se
  ausente, procure na transcrição ou pergunte ao usuário.
- `saida=<caminho>`: arquivo de saída. Default: `docs/FDD.md`.

## Rastreabilidade em três níveis

Um FDD precisa de detalhes que nenhuma reunião define (nomes de campo,
formato de resposta, nomes de evento de log). Inventar sem avisar contamina
o pacote; recusar-se a detalhar deixa o FDD inútil. Por isso classifique
cada detalhe:

1. **Origem na reunião:** cite `[hh:mm] Nome` no texto.
2. **Derivado do código:** siga o padrão que o código já usa (status HTTP das
   classes de erro, formato de paginação, tipo dos ids, nomes no Prisma,
   scripts do `package.json`) e cite o arquivo.
3. **Sem origem:** escreva o detalhe, mas marque com *(proposta do FDD)*,
   para a revisão validar. Explique a marcação no início do documento.

Pontos que a reunião deixou em aberto não são decididos no FDD, a menos que o
usuário peça: descreva as alternativas e o impacto de cada uma numa seção de
pontos em aberto, e nos fluxos indique onde o comportamento depende deles.

## Regras

- Leia o código de fato antes de escrever a integração: todo caminho citado
  precisa existir, ou estar marcado "(a criar)".
- Não contradiga ADRs, RFC ou PRD. Se encontrar conflito, aponte ao usuário
  em vez de escolher sozinho.
- Prefira reaproveitar o que o projeto já tem a introduzir dependências,
  respeitando o que os ADRs decidiram.
- Exemplos de request e response são JSON válidos, coerentes com os schemas
  e com o formato de erro do projeto.
- Português simples e direto, sem travessões do tipo "—".

## Processo

1. Leia transcrição, ADRs, RFC, PRD e todos os arquivos de código que a
   feature toca: o ponto de integração, erros, middlewares, rotas, montagem
   da aplicação, logger, configuração, schema do banco, scripts e testes.
2. Liste o que precisa ser especificado e classifique cada item nos três
   níveis de rastreabilidade.
3. Escreva o FDD seguindo `references/esqueleto-fdd.md`.
4. Verifique com `references/checklist-fdd.md` e corrija o que falhar.
5. Salve no caminho de saída e informe ao usuário o resultado do checklist,
   quantos itens ficaram marcados como proposta e os conflitos encontrados.

# Checklist do FDD

## Critérios de aceite do desafio

- Tem as seções: contexto e motivação técnica, objetivos técnicos, escopo e
  exclusões, fluxos detalhados, contratos públicos, matriz de erros,
  estratégias de resiliência, observabilidade, dependências e
  compatibilidade, critérios de aceite técnicos, riscos e mitigação.
- Os fluxos cobrem criação do evento, processamento, retry e DLQ (ou os
  fluxos equivalentes da feature).
- "Contratos públicos" tem pelo menos 4 endpoints HTTP, cada um com request
  e response de exemplo e status codes.
- A matriz de erros usa o prefixo de erro da feature (ex: `WEBHOOK_`).
- "Integração com o sistema existente" referencia pelo menos 4 caminhos de
  arquivo reais do código base e descreve a integração com cada um.
- "Observabilidade" cita métricas, logs e tracing.

## Qualidade e rastreabilidade

- Todo `[hh:mm] Nome` citado existe na transcrição com aquele falante.
- Todo caminho de código citado existe, ou está marcado "(a criar)".
- Detalhes sem origem estão marcados com *(proposta do FDD)*, e a marcação
  é explicada no início.
- Pontos em aberto não foram decididos sem o usuário; estão na seção de
  pontos em aberto com alternativas e impacto.
- Nada contradiz ADRs, RFC, PRD, transcrição ou código.
- Exemplos JSON são válidos e coerentes com o formato de erro do projeto.
- Sem travessões do tipo "—".

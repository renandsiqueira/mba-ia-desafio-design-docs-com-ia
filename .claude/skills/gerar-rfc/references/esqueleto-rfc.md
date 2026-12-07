# Esqueleto de RFC

Use estes títulos de seção, nesta ordem. Mire em 2 a 4 páginas.

```markdown
# RFC: [Nome da feature]

| Campo | Valor |
| --- | --- |
| Autor | [nome e papel] |
| Status | [Rascunho | Em revisão | Aprovado | Rejeitado] |
| Data | [YYYY-MM-DD] |
| Revisores | [nome (papel), nome (papel), ...] |
| Documentos relacionados | [PRD e pasta de ADRs, com links] |

## Resumo executivo (TL;DR)

[3 a 5 frases: o problema, a proposta em uma linha, as decisões que a sustentam e o que se pede aos revisores.]

## Contexto e problema

[Situação atual e por que ela não serve, com origem. Restrições do sistema existente que moldam a solução, citando o código. Sem repetir o PRD inteiro: linke-o.]

## Proposta técnica

### Visão geral
[A solução em alto nível, em poucos parágrafos ou bullets.]

### Fluxo
[Um diagrama Mermaid simples do caminho principal, opcional, sem detalhe de implementação.]

### Decisões que sustentam a proposta
[Uma linha por decisão, com link para o ADR.]

### Fora desta proposta
[O que foi descartado ou adiado, em uma linha cada.]

## Alternativas consideradas

### [Alternativa descartada na reunião]
- **O que era:** [...]
- **Trade-off que levou ao descarte:** [...] ([hh:mm] Nome)

## Questões em aberto

### Levantadas na reunião
1. **[Tema]:** [o que ficou em aberto e por quê] ([hh:mm] Nome). [O que precisa ser decidido e quando.]

### Identificadas na análise dos ADRs
1. **[Tema]:** [o ponto] (ver [ADR-NNN](...)).

## Impacto e riscos

### Impacto no sistema existente
- [o que muda no código, na operação e nos clientes, com caminhos]

### Riscos
| Risco | Mitigação proposta |
| --- | --- |
| [risco] | [mitigação, com link para ADR quando houver] |

## Decisões relacionadas

- [ADR-NNN: título](adrs/ADR-NNN-....md)
```
